universe   = vanilla
executable = ./conv_format.sh
getenv     = true
transfer_executable = false
log        = conv_format_others.log
error      = conv_format_others.$(Process).error
arguments  = "sys2 sys2_res"
queue
arguments  = "sys3 sys3_res"
queue
arguments  = "sys4 sys4_res"
queue
arguments  = "sys5 sys5_res"
queue
