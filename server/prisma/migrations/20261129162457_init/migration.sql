-- CreateTable
CREATE TABLE `file` (
    `id` VARCHAR(20) NOT NULL,
    `create_time` DATETIME(0) NOT NULL,
    `filename` VARCHAR(50) NOT NULL,
    `filename_original` VARCHAR(250) NOT NULL,
    `file_path` VARCHAR(50) NOT NULL,

    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- CreateTable
CREATE TABLE `org` (
    `id` VARCHAR(20) NOT NULL,
    `level` INTEGER NOT NULL,
    `name` VARCHAR(50) NOT NULL,
    `parent_id` VARCHAR(20) NOT NULL,
    `role_ids` JSON NOT NULL,
    `sequence` INTEGER NOT NULL,
    `is_delete` INTEGER NOT NULL,
    `create_id` VARCHAR(20) NOT NULL,
    `create_time` DATETIME(0) NOT NULL,
    `update_id` VARCHAR(20) NULL,
    `update_time` DATETIME(0) NULL,

    UNIQUE INDEX `name_UNIQUE`(`name`),
    INDEX `index`(`is_delete`),
    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- CreateTable
CREATE TABLE `position` (
    `id` VARCHAR(20) NOT NULL,
    `name` VARCHAR(50) NOT NULL,
    `org_id` VARCHAR(20) NOT NULL,
    `role_ids` JSON NOT NULL,
    `is_delete` INTEGER NOT NULL,
    `create_id` VARCHAR(20) NOT NULL,
    `create_time` DATETIME(0) NOT NULL,
    `update_id` VARCHAR(20) NULL,
    `update_time` DATETIME(0) NULL,

    UNIQUE INDEX `name_UNIQUE`(`name`),
    INDEX `org_INDEX`(`org_id`),
    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- CreateTable
CREATE TABLE `role` (
    `id` VARCHAR(20) NOT NULL,
    `level` INTEGER NOT NULL,
    `name` VARCHAR(50) NOT NULL,
    `parent_id` VARCHAR(20) NOT NULL,
    `router_ids` JSON NOT NULL,
    `sequence` INTEGER NOT NULL,
    `is_delete` INTEGER NOT NULL,
    `create_id` VARCHAR(20) NOT NULL,
    `create_time` DATETIME(0) NOT NULL,
    `update_id` VARCHAR(20) NULL,
    `update_time` DATETIME(0) NULL,

    UNIQUE INDEX `name_UNIQUE`(`name`),
    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- CreateTable
CREATE TABLE `router` (
    `id` VARCHAR(20) NOT NULL,
    `code` VARCHAR(20) NOT NULL,
    `icon` VARCHAR(45) NOT NULL,
    `level` INTEGER NOT NULL,
    `menu` INTEGER NOT NULL,
    `name` VARCHAR(50) NOT NULL,
    `parent_id` VARCHAR(20) NOT NULL,
    `path` VARCHAR(150) NOT NULL,
    `sequence` INTEGER NOT NULL,
    `three_menu` INTEGER NOT NULL,
    `type` VARCHAR(2) NOT NULL,
    `is_delete` INTEGER NOT NULL,
    `create_id` VARCHAR(20) NOT NULL,
    `create_time` DATETIME(0) NOT NULL,
    `update_id` VARCHAR(20) NULL,
    `update_time` DATETIME(0) NULL,

    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- CreateTable
CREATE TABLE `trade` (
    `id` VARCHAR(20) NOT NULL,
    `amount` DECIMAL(10, 2) NOT NULL,
    `belong_id` VARCHAR(20) NOT NULL DEFAULT '',
    `commission` FLOAT NOT NULL,
    `create_id` VARCHAR(20) NOT NULL,
    `create_time` DATETIME(0) NOT NULL,
    `remark` VARCHAR(255) NOT NULL DEFAULT '',
    `status` VARCHAR(2) NOT NULL DEFAULT '',
    `update_id` VARCHAR(20) NOT NULL DEFAULT '',
    `update_time` DATETIME(0) NULL,
    `user_id` VARCHAR(20) NOT NULL,

    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- CreateTable
CREATE TABLE `user` (
    `id` VARCHAR(20) NOT NULL,
    `avatar` VARCHAR(200) NOT NULL DEFAULT '',
    `gender` VARCHAR(1) NOT NULL DEFAULT '',
    `login_name` VARCHAR(50) NOT NULL DEFAULT '',
    `name` VARCHAR(50) NOT NULL DEFAULT '',
    `org_id` VARCHAR(20) NOT NULL,
    `password` VARCHAR(100) NOT NULL DEFAULT '',
    `phone` VARCHAR(13) NOT NULL DEFAULT '',
    `position_id` VARCHAR(20) NOT NULL,
    `role_id` VARCHAR(20) NOT NULL,
    `role_ids` JSON NOT NULL,
    `create_id` VARCHAR(20) NOT NULL,
    `create_time` DATETIME(0) NOT NULL,
    `update_id` VARCHAR(20) NULL,
    `update_time` DATETIME(0) NULL,

    UNIQUE INDEX `login_name_UNIQUE`(`login_name`),
    UNIQUE INDEX `phone_UNIQUE`(`phone`),
    INDEX `org_INDEX`(`org_id`),
    INDEX `position_INDEX`(`position_id`),
    INDEX `role_INDEX`(`role_id`),
    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
