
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
select * from fofaData
where projectId = {{pid}}
union
select * from hunterData
where projectId = {{pid}};

insert into fusionData
select * from tempTable
group by ip, port, host, domain;

select count(projectId) from tempTable
group by ip, port, host, domain;

delete from tempTable;
-- drop table tempTable;
