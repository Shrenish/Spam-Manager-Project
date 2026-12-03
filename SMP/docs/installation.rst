Getting SMP
==============

Installing
-----------
The recommended and easiest way to install SMP is with ``pip``::

    pip install smp
    
In order to upgrade your SMP version run::
 
    pip install --upgrade smp


Compatibility
-------------

SMP is compatible with the following Python versions and implementations:

   - Python 2.6
   - Python 2.7
   - Python 3.2+
   - PyPy
   - PyPy3

SMP will also work on Windows. 

Downloading
------------

If you don't want to or cannot use ``pip`` to download and install SMP. You
can do so directly from the source::

    python setup.py install
    
You can find the latest and older versions of SMP on 
`PyPI <https://pypi.python.org/pypi/smp>`_.

Dependencies
-------------

SMP Client
^^^^^^^^^^^^^

If you plan on only using SMP to check message against our public server,
then there are no required dependencies.

SMP Server
^^^^^^^^^^^^^

If you want to host your own SMP Server then you will need an appropriate 
back-end engine. Depending on what engine you want to use you will also need 
to install the required python dependecies. Please see :ref:`server-engines`
for more details.

The SMP also support the `gevent library <http://www.gevent.org/>`_. If you 
want to use this feature then you will need to first install it. 

