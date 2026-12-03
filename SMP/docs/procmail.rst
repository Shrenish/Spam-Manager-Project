Procmail
=========

To use SMP in a procmail system, consider using the following simple recipe::

    :0 Wc
    | smp check
    :0 a
    smp-caught

If you prefer, you can merely add a header to message marked with SMP,  
instead of immediately filtering them into a separate folder::

    :0 Wc
    | smp check
    :0 Waf
    | formail -A 'X-SMP: spam'


