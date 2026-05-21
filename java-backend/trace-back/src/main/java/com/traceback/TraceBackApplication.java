package com.traceback;

import org.springframework.boot.SpringApplication;
import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
@MapperScan("com.traceback.mapper")
public class TraceBackApplication {

    public static void main(String[] args) {
        SpringApplication.run(TraceBackApplication.class, args);

        System.out.println("====================");
        System.out.println("当前项目运行的 Java 版本是：" + System.getProperty("java.version"));
        System.out.println("====================");
    }
}
