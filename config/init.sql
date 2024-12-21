
drop table project;
-- searchType
-- 1 代表使用公司模糊名搜索[从天眼查出发]
-- 2 代表使用公司精准名搜索[从icp备案出发]
-- 3 代表使用搜索引擎搜索[从fofa, hunter出发]
-- 4,5 预留搜索方式
create table project(
    projectId int primary key,
    projectName varchar(100) not null unique,
    searchType int check ( searchType in (1, 2, 3, 4, 5) ),
    searchSyntax varchar(100),
    state int not null check ( state in (-1, 0, 1) )
);

drop table fofaData;
-- fofa查询数据
create table fofaData(
    projectId int,
    ip varchar(20) not null,
    port int not null,
    host varchar(250) not null,
    domain varchar(200) not null,
    icp varchar(100) not null,
    title varchar(200) not null,
    city varchar(50) not null,
    state int not null check ( state in (-1, 0, 1) )
);

drop table hunterData;
-- hunter查询数据
create table hunterData(
    projectId int,
    ip varchar(20) not null,
    port int not null,
    host varchar(250) not null,
    domain varchar(200) not null,
    icp varchar(100) not null,
    title varchar(200) not null,
    city varchar(50) not null,
    state int not null check ( state in (-1, 0, 1) )
);

drop table fusionData;
-- 域名 + ip + port全部相等的前提下只将fofa的数据留下
-- 不一样都留下
create table fusionData(
    projectId int,
    ip varchar(20) not null,
    port int not null,
    host varchar(250) not null,
    domain varchar(200) not null,
    icp varchar(100) not null,
    title varchar(200) not null,
    city varchar(50) not null,
    state int not null check ( state in (-1, 0, 1) )
);

insert into project values (0, 'test', null, null, 0);
insert into fofaData values (0, '127.0.0.1', '80', 'http://127.0.0.1', 'localhost', 'test1', 'test1', 'test1', 0);
insert into fofaData values (0, '127.0.0.1', '4399', 'https://127.0.0.1:4399', 'localhost', 'test', 'test', 'test', 0);
insert into hunterData values (0, '127.0.0.1', '80', 'http://127.0.0.1', 'localhost', 'test', 'test', 'test', 0);
insert into hunterData values (0, '127.0.0.1', '8080', 'http://127.0.0.1:8080', 'localhost', 'test', 'test', 'test', 0);
insert into hunterData values (0, '127.0.0.1', '4399', 'http://127.0.0.1:4399', 'localhost', 'test', 'test', 'test', 0);
