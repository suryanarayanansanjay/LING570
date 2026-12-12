universe = vanilla
executable = ./ppl.sh
getenv = true
transfer_executable = false
log = ppl_others.log
error = ppl_others.$(Process).error
arguments = "./wsj_sec0_19.lm 0.1 0.1 0.8 /mnt/dropbox/26-27/570/hw3/examples/wsj_sec22.word ./ppl_0.1_0.1_0.8"
queue
arguments = "./wsj_sec0_19.lm 0.2 0.3 0.5 /mnt/dropbox/26-27/570/hw3/examples/wsj_sec22.word ./ppl_0.2_0.3_0.5"
queue
arguments = "./wsj_sec0_19.lm 0.2 0.5 0.3 /mnt/dropbox/26-27/570/hw3/examples/wsj_sec22.word ./ppl_0.2_0.5_0.3"
queue
arguments = "./wsj_sec0_19.lm 0.2 0.7 0.1 /mnt/dropbox/26-27/570/hw3/examples/wsj_sec22.word ./ppl_0.2_0.7_0.1"
queue
arguments = "./wsj_sec0_19.lm 0.2 0.8 0 /mnt/dropbox/26-27/570/hw3/examples/wsj_sec22.word ./ppl_0.2_0.8_0"
queue
arguments = "./wsj_sec0_19.lm 1.0 0 0 /mnt/dropbox/26-27/570/hw3/examples/wsj_sec22.word ./ppl_1.0_0_0"
queue
