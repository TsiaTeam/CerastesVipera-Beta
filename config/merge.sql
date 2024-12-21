
-- 融合fofa, hunter两张表

-- 删除临时表
drop table if exists tempTable;

-- 创建临时表
create TEMP table tempTable(
    projectId int,
    ip varchar(20) not null,
    port int not null,
    host varchar(250) not null,
    domain varchar(200) not null,
    icp varchar(100) not null,
    title varchar(200) not null,
    city varchar(50) not null,
    state int check ( state in (-1, 0, 1) )
);

-- 筛选数据后添加到临时表中
insert into tempTable
select * from fofaData
where projectId = {{pid}}
union
select * from hunterData
where projectId = {{pid}};

-- 临时表去重后添加到fusion表中
insert into fusionData
select * from tempTable
group by ip, port, host, domain;

-- 返回添加到fusion表中数据条数
select count(projectId) from tempTable
group by ip, port, host, domain;

-- 清空并删除临时表
delete from tempTable;
-- drop table tempTable;
