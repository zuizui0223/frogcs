library(maxnet)
library(digest)
args=commandArgs(trailingOnly=TRUE); S=args[1]; O=args[2]
dir.create(O,recursive=TRUE,showWarnings=FALSE)
read=function(f) read.csv(file.path(S,paste0(f,'.csv.gz')),check.names=FALSE)
taxa=read('training_presence_environment'); bg=read('background'); site=read('primary_site_landscape_context'); env=read('naamp_site_environment'); env=env[match(site$site,env$site),]
stopifnot(nrow(site)==4248,all(env$site==site$site))
cols=c('bio1','bio4','bio12','bio15','water')
taxa=taxa[order(taxa$id),]
thin=function(d) d[!duplicated(paste(floor((d$lon+180)*6),floor((90-d$lat)*6))),]
fold=function(d,n) vapply(paste(floor(d$lon/n),floor(d$lat/n),sep=','),function(s) { h=digest(s,algo='sha256',serialize=FALSE); (strtoi(substr(h,1,4),16L)*65536+strtoi(substr(h,5,8),16L))%%5 },numeric(1))
species=sort(unique(taxa$species[taxa$guild=='Odonata'|grepl('^(Ambystoma |Notophthalmus )',taxa$species)]))
species=species[vapply(species,function(s)sum(taxa$species==s)>=30,logical(1))]
stopifnot(length(species)==11)
score=function(m,x) as.numeric(predict(m,x,clamp=FALSE,type='link'))
library(ENMeval)
writeLines(capture.output(sessionInfo()),file.path(O,'session.txt'))
tasks=expand.grid(background=c("uniform","target_group"),sp=species,stringsAsFactors=FALSE)
stopifnot(requireNamespace('ecospat'))
jobs=expand.grid(j=1:22,fc=c('LQ'),stringsAsFactors=FALSE)
run=function(i){
 j=jobs$j[i];fc=jobs$fc[i];q=file.path(O,paste0(j,'_',fc))
 if(file.exists(paste0(q,'.rds')))return(TRUE)
 typ=tasks$background[j];s=tasks$sp[j];p=taxa[taxa$species==s,];g=p$guild[1]
 b=if(typ=='uniform') bg else thin(taxa[taxa$guild==g&taxa$species!=s,])
 cc=c('lon','lat',cols)
 gr=get.block(p[,c('lon','lat')],b[,c('lon','lat')])
 go=function(rm){
 e=ENMevaluate(occs=p[,cc],bg=b[,cc],algorithm='maxnet',partitions='block',partition.settings=list(orientation='lat_lon'),tune.args=list(fc=fc,rm=rm),other.settings=list(other.args=list(maxit=1000000),validation.bg='partition',addsamplestobackground=FALSE,removeduplicates=FALSE,pred.type='cloglog'),doClamp=FALSE,raster.preds=FALSE,quiet=TRUE,rmm=list())
 m=eval.models(e);r=as.data.frame(eval.results(e))
 stopifnot(identical(as.character(r$tune.args),names(m)))
 list(r=cbind(j,background=typ,species=s,guild=g,nocc=nrow(p),nbg=nrow(b),r),f=cbind(j,eval.results.partitions(e)),v=sapply(m,function(mod) findInterval(score(mod,env[,cols]),sort(score(mod,bg[,cols])))/nrow(bg)),m=m)
 }
 z=tryCatch(list(go(1:5)),error=function(e){cat('retry',i,conditionMessage(e),'\n');lapply(1:5,function(u)tryCatch(go(u),error=function(e){cat('failed',i,u,conditionMessage(e),'\n');NULL}))})
 z=Filter(Negate(is.null),z);stopifnot(length(z)>0)
 saveRDS(unlist(lapply(z,function(x)x$m),recursive=FALSE),paste0(q,'.rds'),compress=FALSE)
 for(k in c('r','f','v'))write.csv(do.call(if(k=='v')cbind else rbind,lapply(z,'[[',k)),paste0(q,k,'.csv'),row.names=FALSE)
 write.csv(data.frame(j,fold=1:4,n=tabulate(gr$occs.grp,4),nb=tabulate(gr$bg.grp,4)),paste0(q,'n.csv'),row.names=FALSE)
 cat('done',i,j,fc,'\n');TRUE
}
print(parallel::mclapply(as.integer(args[-(1:2)]),function(i)tryCatch(run(i),error=function(e){cat('ERR',i,conditionMessage(e),'\n');FALSE}),mc.cores=8,mc.preschedule=FALSE))
