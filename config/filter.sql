
-- select * from {{table}};
drop table if exists tempTable;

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

insert into tempTable
select * from {{table}}
where projectId = {{pid}}
group by ip, port, host, domain
having count(projectId) > 1;

delete from {{table}}
where ({{syntax}}) in (
    select {{syntax}}
    from tempTable
    where projectId = {{pid}}
);

insert into {{table}}
select * from tempTable;

select * from {{table}};

delete from tempTable;
-- drop table tempTable;
