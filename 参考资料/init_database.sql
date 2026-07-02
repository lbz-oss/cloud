-- ============================================
-- 课程资料分享平台 - 数据库初始化脚本
-- 数据库类型：MySQL 5.7 / 8.0
-- 使用方法：复制到云数据库控制台的 SQL 窗口执行
-- ============================================

-- 第一步：创建数据库（如果还不存在）
CREATE DATABASE IF NOT EXISTS course_share
  DEFAULT CHARACTER SET utf8mb4          -- 支持中文和emoji
  DEFAULT COLLATE utf8mb4_unicode_ci;    -- 排序规则

-- 选中这个数据库，后续操作都在这个库里进行
USE course_share;

-- ============================================
-- 表1：用户表（users）
-- 存什么：注册用户的基本信息
-- ============================================
CREATE TABLE IF NOT EXISTS users (
    id         INT           PRIMARY KEY AUTO_INCREMENT   COMMENT '用户ID，自动递增',
    username   VARCHAR(50)   NOT NULL UNIQUE              COMMENT '用户名，不能重复',
    password   VARCHAR(255)  NOT NULL                     COMMENT '密码（加密后存储）',
    email      VARCHAR(100)                               COMMENT '邮箱',
    role       ENUM('student','admin') DEFAULT 'student'  COMMENT '角色：学生或管理员',
    created_at DATETIME      DEFAULT CURRENT_TIMESTAMP    COMMENT '注册时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ============================================
-- 表2：资料表（materials）
-- 存什么：用户上传的课程资料信息
-- ============================================
CREATE TABLE IF NOT EXISTS materials (
    id             INT           PRIMARY KEY AUTO_INCREMENT  COMMENT '资料ID',
    title          VARCHAR(200)  NOT NULL                    COMMENT '资料标题',
    description    TEXT                                      COMMENT '资料描述（可空）',
    file_url       VARCHAR(500)  NOT NULL                    COMMENT 'OSS/COS文件访问地址',
    file_size      BIGINT                                    COMMENT '文件大小（字节）',
    download_count INT           DEFAULT 0                   COMMENT '被下载次数',
    uploader_id    INT           NOT NULL                    COMMENT '上传者ID，关联users表',
    created_at     DATETIME      DEFAULT CURRENT_TIMESTAMP   COMMENT '上传时间',

    -- 外键约束：uploader_id 必须对应 users 表中存在的用户
    CONSTRAINT fk_materials_uploader
        FOREIGN KEY (uploader_id) REFERENCES users(id)
        ON DELETE CASCADE   -- 用户被删除时，他上传的资料也一起删除
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资料表';

-- ============================================
-- 表3：评论表（comments）
-- 存什么：用户对资料的评论，支持嵌套回复
-- ============================================
CREATE TABLE IF NOT EXISTS comments (
    id          INT           PRIMARY KEY AUTO_INCREMENT  COMMENT '评论ID',
    content     TEXT          NOT NULL                    COMMENT '评论内容',
    user_id     INT           NOT NULL                    COMMENT '评论者ID，关联users表',
    material_id INT           NOT NULL                    COMMENT '所属资料ID，关联materials表',
    parent_id   INT           DEFAULT NULL                COMMENT '父评论ID，NULL=直接评论，非NULL=回复某条评论',
    created_at  DATETIME      DEFAULT CURRENT_TIMESTAMP   COMMENT '评论时间',

    -- 外键约束
    CONSTRAINT fk_comments_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE,   -- 用户删除时他的评论也删除

    CONSTRAINT fk_comments_material
        FOREIGN KEY (material_id) REFERENCES materials(id)
        ON DELETE CASCADE,   -- 资料删除时相关评论也删除

    CONSTRAINT fk_comments_parent
        FOREIGN KEY (parent_id) REFERENCES comments(id)
        ON DELETE CASCADE    -- 父评论删除时子回复也删除
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评论表';

-- ============================================
-- 第四步：插入一些测试数据（可选）
-- 开发阶段用来测试接口，答辩前可以清掉
-- ============================================

-- 插入一个测试管理员
INSERT INTO users (username, password, email, role) VALUES
('admin', 'admin123', 'admin@test.com', 'admin');

-- 插入两个测试学生
INSERT INTO users (username, password, email, role) VALUES
('zhangsan', '123456', 'zhangsan@test.com', 'student'),
('lisi', '123456', 'lisi@test.com', 'student');

-- 插入一条测试资料
INSERT INTO materials (title, description, file_url, file_size, uploader_id) VALUES
('计算机网络期末试卷', '2024年秋季计算机网络期末考试真题', 'https://example-bucket.oss-cn-hangzhou.aliyuncs.com/test.pdf', 1024000, 2);

-- 插入一条测试评论
INSERT INTO comments (content, user_id, material_id, parent_id) VALUES
('感谢分享！很有帮助', 3, 1, NULL);
