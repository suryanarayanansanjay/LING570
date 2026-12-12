universe   = vanilla
executable = ./create_2gram_hmm.sh
getenv     = true
transfer_executable = false
log        = create_2gram_hmm.log
error      = create_2gram_hmm.$(Process).error
arguments  = "/dropbox/26-27/570/hw4/examples/wsj_sec0.word_pos 2g_hmm"
queue
