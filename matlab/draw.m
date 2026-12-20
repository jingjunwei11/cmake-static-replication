function draw
% MATLAB R2025b. Run from the root: addpath('matlab'); draw
out='rendered';if ~isfolder(out),mkdir(out);end
loadcsv=@(p)readtable(p,'TextType','string','VariableNamingRule','preserve');
z=loadcsv('reference/projects.csv');
x=loadcsv('reference/counts.csv');
o=loadcsv('reference/overlap.csv');
w=loadcsv('reference/micro.csv');
r=loadcsv('repeat/runs.csv');
pp=loadcsv('data/paper.csv');
assert(height(z)==37 && all(z.project==r.project))
assert(sum(z.labels)==159 && sum(z.matched)==x.matched(1))
s=strings(0);
for i=1:height(z)
    a=z(i,:); name=replace(a.project,"_","\_");
    v=string([a.files a.visited a.labels a.alerts a.matched a.matched-a.onlyProject+a.onlySingle]);
    s(end+1)=join([name v compose('%.2f',[a.wall r.wall(i)]) compose('%.1f',a.peak)]," & ");
end
rows(out,'projects',s);
s=strings(0);names=["合计","操作无效","类型不匹配"];
for i=[2 3 1]
    a=x(i,:);
    s(end+1)=join([names(i) string([a.labels a.alerts a.matched a.missed a.extra])]," & ");
end
rows(out,'counts',s);
s=strings(0);names=["项目分析","单文件分析","Tree-sitter","CMake-Lint","cmakelint"];
for i=1:height(o)
    a=o(i,:);s(end+1)=join([names(i) string([a.flagged a.overlap a.elsewhere])]," & ");
end
rows(out,'overlap',s);
s=strings(0);
for i=1:2:height(w)
    a=w(i:i+1,:);
    u=["无","有","分支"]; k=["赋值","自定义命令"];
    s(end+1)=join([u(ceil(i/4)) k(1+mod((i-1)/2,2)) string([a.expected(1) a.sonar(1) a.expected(2) a.sonar(2)])]," & ");
end
rows(out,'micro',s);
a=x(1,:);
s=[join(["原论文实验" string([pp.projects pp.reported pp.accepted]) compose('%.2f',[pp.falsePositiveRate pp.recall])]," & "), ...
join(["复现实验" "37" string(a.matched) "--" compose('%.2f',100*[a.extra/a.alerts a.matched/a.labels])]," & ")];
rows(out,'original',s);
f=figure('Visible','off','Color','w','Position',[50 60 445 255]);ax=axes(f);hold on
p=z(z.onlyProject>0,:);
[~,ix]=sort(p.onlyProject,'descend');p=p(ix,:);
a=p.matched-p.onlyProject; b=p.matched;
for j=1:height(p)
    plot([a(j) b(j)],[j j],'-','Color',[.35 .35 .35],'LineWidth',1.3)
    text(-6.9,j,p.project(j),'Interpreter','none','FontSize',11,'VerticalAlignment','middle')
end
h=plot(a,1:height(p),'ko','MarkerFaceColor','w','MarkerSize',7,'LineWidth',1.2);
g=plot(b,1:height(p),'ks','MarkerFaceColor','k','MarkerSize',6);
set(ax,'YTick',[],'YColor','none','YDir','reverse','XTick',0:2:10,'XLim',[-7 10.4],'YLim',[0.45 5.55],'XGrid','on')
xlabel('Matched labels')
legend([h g],{'Single file','Project'},'Location','northoutside','Orientation','horizontal','Box','off')
finish(f,ax,out,'pairs')
f=figure('Visible','off','Color','w','Position',[50 60 440 276]);ax=axes(f);
loglog(z.visited,z.wall,'ko','MarkerSize',6,'LineWidth',1.1,'MarkerFaceColor',[.8 .8 .8]);hold on
for id=["root","mlir","MegEngine","libc"]
   a=z(z.project==id,:);
   if id=="root", name="ROOT";else,name=id;end
   dx=1.18;dy=1.16;pos='left';
   if id=="mlir" || id=="root",dx=.84;dy=1.2;pos='right';end
   if id=="libc",dx=1;dy=.42;pos='center';end
   text(a.visited*dx,a.wall*dy,name,'HorizontalAlignment',pos,'FontSize',11);
end
set(ax,'XLim',[.78 1000],'YLim',[.02 180],'XTick',[1 10 100 1000],'YTick',[.1 1 10 100],'YTickLabel',{'0.1','1','10','100'},'XTickLabel',{'1','10','100','1000'},'YGrid','on','XMinorTick','off','YMinorTick','off','YMinorGrid','off')
xlabel('Files read by the parser');ylabel('Elapsed time (s)')
finish(f,ax,out,'cost')
orig=loadcsv('data/recent.csv');
m=loadcsv('reference/smellSummary.csv');
k=loadcsv('reference/clones.csv');
v=loadcsv('reference/validation.csv');
s=strings(0); names=["复杂度","重复查包","通配符"];
for i=1:3
    a=m(2*i-1,:); b=m(2*i,:);
    s(end+1)=join([names(i) string(orig.published(i+2)) compose('%.1f',100*orig.published(i+5)) string([a.events a.affected]) compose('%.1f',100*a.affected/a.files) string(b.affected)]," & ");
end
rows(out,'smell',s);
s=strings(0);
for i=1:4
    a=k(i,:);b=k(i+4,:);
    s(end+1)=join(string([a.minimum a.eligible a.clones b.clones a.clones-b.clones])," & ");
end
rows(out,'clone',s);
s=strings(0); names=["$d\leq 1$","$d>1$","全部"];
for i=1:3
    a=v(i,:);
    assert(a.failed+a.exceptions+a.accepted+a.rejected==a.pairs)
    s(end+1)=join([names(i) string([a.pairs a.failed a.exceptions a.accepted a.rejected])]," & ");
end
rows(out,'checks',s);
t=loadcsv('reference/corpus.csv');
s=strings(0); names=["工作流数","仓库数","整份克隆","最大类规模","演化记录","版本对"];
observed=[k.files(2) k.repos(2) k.clones(2) k.largest(2) t.histories t.pairs];
for i=1:6
    s(end+1)=join([names(i) string(orig.published(8+i)) string(observed(i))]," & ");
end
rows(out,'datasets',s);

end
function rows(out,n,s)
fid=fopen(fullfile(out,[n '.tex']),'w','n','UTF-8');
for j=1:numel(s),fprintf(fid,'%s\n',char(s(j)+" \\"));end
fclose(fid);
end
function finish(f,ax,out,name)
set(ax,'FontName','Helvetica','FontSize',11.5,'Box','off','TickDir','out','LineWidth',.7);
exportgraphics(f,fullfile(out,[name '.pdf']),'ContentType','vector','BackgroundColor','white','Padding',3);
close(f)
end
