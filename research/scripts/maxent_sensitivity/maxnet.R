# Standard maxnet sensitivity: same focal taxa and background points as the original.
# Default regularization multiplier 1; LQ features keep original background.
# Flexible default features add presence samples to background uniformly across both background schemes (package default).
# No clamping, matching original replay. The previous no-add flexible target-group run failed convergence.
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
fit=function(p,x,cl) maxnet(p,x,f=maxnet.formula(p,x,classes=cl),regmult=1,addsamplestobackground=(cl=='default'))
score=function(m,x) as.numeric(predict(m,x,clamp=FALSE,type='link'))
auc=function(y,v) { n=sum(y==1); m=sum(y==0); (sum(rank(v)[y==1])-n*(n+1)/2)/(n*m)}
scores=data.frame(site=site$site); a=list(); n=0
for (cl in c('lq','default')) for (btype in c('uniform','target_group')){
 for (guild in c('Odonata','Caudata')){
  vals=list()
  for (s in species[species %in% taxa$species[taxa$guild==guild]]){
   p=taxa[taxa$species==s,]; b=if(btype=='uniform') bg else thin(taxa[taxa$guild==guild&taxa$species!=s,])
   x=rbind(p[,cols],b[,cols]); y=c(rep(1,nrow(p)),rep(0,nrow(b))); xy=rbind(p[,c('lon','lat')],b[,c('lon','lat')])
   m=fit(y,x,cl); ref=sort(score(m,bg[,cols])); v=score(m,env[,cols]); vals[[s]]=findInterval(v,ref)/length(ref)
   for(sz in c(2,4)){ f=fold(xy,sz); for(k in 0:4){ t=f==k; if(sum(y[t]==1)<5||sum(y[t]==0)<20||sum(y[!t]==1)<20||sum(y[!t]==0)<20)next
    mod=fit(y[!t],x[!t,],cl); n=n+1;a[[n]]=data.frame(background=btype,guild=guild,species=s,algorithm=paste0('maxnet_',cl),block_degrees=sz,fold=k,positive_test=sum(y[t]==1),background_test=sum(y[t]==0),auc=auc(y[t],score(mod,x[t,])))
   }}
   cat(btype,cl,s,'\n')
  }
  scores[[paste(btype,paste0('maxnet_',cl),guild,sep='_')]]=rowMeans(do.call(cbind,vals))
  write.csv(do.call(rbind,a),file.path(O,'maxnet_auc_folds.csv'),row.names=FALSE)
  write.csv(scores,file.path(O,'maxnet_site_scores.csv'),row.names=FALSE)
 }
}
write.csv(scores,file.path(O,'maxnet_site_scores.csv'),row.names=FALSE);write.csv(do.call(rbind,a),file.path(O,'maxnet_auc_folds.csv'),row.names=FALSE)
writeLines(capture.output(sessionInfo()),file.path(O,'maxnet_session_info.txt'))
