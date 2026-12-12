universe   = vanilla
executable = ./viterbi.sh
getenv     = true
transfer_executable = false
log        = viterbi_others.log
error      = viterbi_others.$(Process).error
arguments  = "/mnt/dropbox/26-27/570/hw5/examples/hmm2 /mnt/dropbox/26-27/570/hw5/examples/test.word sys2"
queue
arguments  = "/mnt/dropbox/26-27/570/hw5/examples/hmm3 /mnt/dropbox/26-27/570/hw5/examples/test.word sys3"
queue
arguments  = "/mnt/dropbox/26-27/570/hw5/examples/hmm4 /mnt/dropbox/26-27/570/hw5/examples/test.word sys4"
queue
arguments  = "/mnt/dropbox/26-27/570/hw5/examples/hmm5 /mnt/dropbox/26-27/570/hw5/examples/test.word sys5"
queue
