
-- select * from {{table}};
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

-- 筛选fusion中 目标项目 的重复项并添加到临时表中
insert into tempTable
select * from {{table}}
where projectId = {{pid}}
group by ip, port, host, domain
having count(projectId) > 1;

-- 删除所有重复
-- 精准去重 >> projectId, ip, port, host, domain, icp, title, city, state
-- 智能去重 >> ip, port, host, domain
-- 去重可以选择先精准去重然后再智能去重
delete from {{table}}
where ({{syntax}}) in (
    select {{syntax}}
    from tempTable
    where projectId = {{pid}}
);

-- 将被保留的一条重复数据添加回fusion
insert into {{table}}
select * from tempTable;

-- 返回fusion查询结果
select * from {{table}};

-- 清空临时表
delete from tempTable;
-- drop table tempTable;
