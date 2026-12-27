# pub.sh n : pousse les fichiers d'un épisode dans rawi-assets/tahqiqat/n
n=$1; R=/home/claude/rawi-assets/tahqiqat/$n; mkdir -p $R/src; cd /home/claude/ep/$n
rm -f $R/video.part*; split -b 90m -d -a 1 out/video.mp4 $R/video.part; cp out/short.mp4 $R/short.mp4; cp out/mini.jpg out/cover.jpg out/ar.srt $R/; cp script.py plan.py al.json $R/src/
cd /home/claude/rawi-assets; git add tahqiqat/$n; git commit -qm "تحقيقات $n" ; for i in 1 2 3; do git push -q origin HEAD && break; sleep 5; done; ls -la $R; git rev-parse HEAD; git status -sb | head -1
