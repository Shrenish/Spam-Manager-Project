ReadyExec
==========

`ReadyExec <http://readyexec.sourceforge.net/>`_ is a system to eliminate the  
high startup-cost of executing scripts repeatedly. If you execute SMP a lot, 
you might be interested in installing ReadyExec and using it with SMP.

To use SMP with ReadyExec, the readyexecd.py server needs to be started as::

    readyexecd.py socket_file smp.client.run
    
``socket_file`` can be any (non-existing) filename you wish ReadyExec to use, 
such as /tmp/smp::

    readyexecd.py /tmp/smp smp.client.run
    
Individual clients are then executed as::

    readyexec socket_file options command cmd_options
    
For example::

    readyexec /tmp/smp check
    readyexec /tmp/smp report
    readyexec /tmp/smp whitelist --style=mbox
    readyexec /tmp/smp -d ping



