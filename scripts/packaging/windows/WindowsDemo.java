package com.example.dormitory;

import org.springframework.boot.SpringApplication;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

import java.awt.Desktop;
import java.io.*;
import java.net.URI;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.security.SecureRandom;
import java.sql.*;
import java.util.*;

final class WindowsDemo {
    private static final Path HOME = Path.of("data");
    private static final Path DB = HOME.resolve("demo.db");
    private static final String JDBC = "jdbc:sqlite:./data/demo.db?busy_timeout=10000&foreign_keys=on";
    private static final String[][] PEOPLE = {
        {"admin",     "admin",     "管理员"},
        {"manager",   "manager",   "楼栋宿管"},
        {"counselor", "counselor", "辅导员"},
        {"DEMO001",   "student",   "学生"},
        {"worker",    "worker",    "维修人员"}
    };

    private static String demoPassword() {
        var random = new SecureRandom();
        var chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
        var result = new StringBuilder();
        for (int i=0; i<12; ++i) {
            if (i == 4 || i == 8) result.append('-');
            result.append(chars.charAt(random.nextInt(chars.length())));
        }
        return result.toString();
    }

    private static void seed(Connection c) throws Exception {
        var scripts = new ResourceDatabasePopulator();
        scripts.setSqlScriptEncoding("UTF-8");
        for (String name : List.of("db/schema-sqlite.sql", "db/business-sqlite.sql", "demo-rows.sql"))
            scripts.addScript(new ClassPathResource(name));
        scripts.populate(c);
        try (var s = c.createStatement()) {
            s.execute("CREATE TABLE portable_demo_account(user_id INTEGER PRIMARY KEY,last_demo_hash TEXT NOT NULL)");
            s.executeUpdate("INSERT INTO manager_building(username,building_id) SELECT 'manager',id FROM building WHERE name='示例一号楼'");
            s.executeUpdate("INSERT INTO student_profile(student_id,counselor) SELECT id,'counselor' FROM student WHERE student_id IN ('DEMO001','DEMO002')");
        }
    }

    // Only refresh the five synthetic accounts whose last generated password has not been changed.
    private static List<String> prepare(String code) throws Exception {
        boolean first = Files.notExists(DB);
        var active = new ArrayList<String>();
        var encoder = new BCryptPasswordEncoder(12);
        Class.forName("org.sqlite.JDBC");
        try (var c = DriverManager.getConnection(JDBC)) {
            c.setAutoCommit(false);
            if (first) seed(c);
            try (var s = c.createStatement();
                 var rs = s.executeQuery("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='portable_demo_account'")) {
                if (!rs.next() || rs.getInt(1) != 1)
                    throw new IOException("该文件并非体验版创建的数据库。请将原压缩包解压到新文件夹。");
            }
            try (var create = c.prepareStatement("INSERT INTO user(username,password,role,real_name,is_initialized) VALUES(?,?,?,?,1)");
                 var change = c.prepareStatement("UPDATE user SET password=? WHERE username=? AND role=? AND EXISTS (SELECT 1 FROM portable_demo_account a WHERE a.user_id=user.id AND a.last_demo_hash=user.password) AND NOT EXISTS (SELECT 1 FROM account_policy p WHERE p.username=user.username AND p.enabled=0)");
                 var remember = c.prepareStatement("INSERT OR REPLACE INTO portable_demo_account(user_id,last_demo_hash) SELECT id,password FROM user WHERE username=?")) {
                for (String[] p : PEOPLE) {
                    String hash = encoder.encode(code);
                    if (first) {
                        create.setString(1,p[0]); create.setString(2,hash); create.setString(3,p[1]);
                        create.setString(4,"示例"+p[2]); create.executeUpdate();
                    } else {
                        change.setString(1,hash); change.setString(2,p[0]); change.setString(3,p[1]);
                        if (change.executeUpdate() == 0) continue;
                    }
                    remember.setString(1,p[0]); remember.executeUpdate();
                    active.add(p[0]);
                }
            }
            c.commit();
        }
        return active;
    }

    static void run() throws Exception {
        Files.createDirectories(HOME);
        try (var channel = FileChannel.open(HOME.resolve("running.lock"), StandardOpenOption.CREATE, StandardOpenOption.WRITE);
             var lock = channel.tryLock()) {
            if (lock == null) {
                System.out.println("这份体验包已在运行，请查看原启动窗口。按回车关闭本窗口。");
                System.in.read();
                return;
            }
            System.out.println("高校宿舍资源与住宿服务管理系统   v@VERSION@  /  Windows 本地体验版");
            System.out.println(Files.notExists(DB) ? "正在创建虚构的校园数据和演示账号，请稍候…" : "正在载入上次的演示数据，请稍候…");
            String code = demoPassword();
            var active = prepare(code);
            var app = new SpringApplication(DormitoryApplication.class);
            app.setHeadless(false);
            try (var ctx = app.run("--spring.config.location=classpath:/application.properties",
                    "--spring.profiles.active=sqlite", "--spring.datasource.url="+JDBC,
                    "--spring.datasource.driver-class-name=org.sqlite.JDBC", "--spring.web.resources.add-mappings=true",
                    "--server.address=127.0.0.1","--server.port=0","--server.forward-headers-strategy=none",
                    "--server.servlet.session.cookie.name=DORMDEMO","--server.servlet.session.cookie.secure=false",
                    "--spring.main.banner-mode=off","--logging.level.root=ERROR","--app.upload-dir=data/uploads",
                    "--app.bootstrap-admin-password=","--deepseek.api.key=")) {
                int port = ctx.getEnvironment().getRequiredProperty("local.server.port",Integer.class);
                String url = "http://127.0.0.1:"+port+"/";
                System.out.println("\n  系统已启动    "+url+"\n");
                if (!active.isEmpty()) System.out.println("  本次体验密码    "+code+"    （含短横线）\n");
                for (String[] p : PEOPLE)
                    System.out.printf("  %-12s  %s%s%n",p[0],p[2],active.contains(p[0])?"":"  （已改密或停用）");
                System.out.println("\n  先用 admin 查看数据概览。切换角色前请先退出登录。");
                System.out.println("  仅限本机演示，请勿录入真实个人信息。");
                System.out.println("  若浏览器未打开，请复制上方网址。使用时请保留本窗口。");
                System.out.println("\n  按回车停止系统并关闭窗口。");
                if (!"1".equals(System.getenv("DORM_DEMO_NO_BROWSER"))) {
                    try { Desktop.getDesktop().browse(URI.create(url)); }
                    catch (Exception ignored) { System.out.println("  无法自动打开默认浏览器，请手动打开上方网址。"); }
                }
                new BufferedReader(new InputStreamReader(System.in)).readLine();
                System.out.println("正在停止本机服务…");
            }
        }
    }
}
