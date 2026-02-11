"""
Definition of urls for EquinoxTest.
"""

from datetime import datetime
from django.conf.urls import patterns, url, include
from django.contrib import admin


admin.autodiscover()
# Uncomment the next lines to enable the admin:


urlpatterns = patterns('',
    # Examples:
    url(r'^$', 'app.views.tableau_bord', name='tableau_bord'),
    url(r'^api/', include('api.urls')),
    url(r'^auth/$', 'app.views.authentification',name='authentification'),
    url(r'^deconnexion/$', 'app.views.deconnexion',name='deconnexion'),
  
    # Uncomment the admin/doc line below to enable admin documentation:
     url(r'^admin/doc/', include('django.contrib.admindocs.urls')),

    # Uncomment the next line to enable the admin:
     url(r'^admin/', include(admin.site.urls)),


    # Url vers TEST
    url(r'^tests/$', 'app.views.tests', name='tests'),
    url(r'^tests/creation/$', 'app.views.test_creation', name='test_creation'),
    url(r'^tests/(?P<id>[0-9]+)$', 'app.views.test_detail', name='test_detail'),
    url(r'^tests/(?P<id>[0-9]+)/modifier$', 'app.views.test_modification', name='test_modification'),
    url(r'^suites/$', 'app.views.suites', name='suites'),
    url(r'^suites/(?P<id>[0-9]+)$', 'app.views.suite_detail', name='suite_detail'),
    url(r'^executions/(?P<id>[0-9]+)$', 'app.views.test_run_detail', name='test_run_detail'),
    url(r'^suite_ajouter_tests', 'app.views.suite_ajouter_tests', name='suite_ajouter_tests'),
    url(r'^suite_supprimer', 'app.views.suite_supprimer', name='suite_supprimer'),
    url(r'^suite_modifier_ordre','app.views.suite_modifier_ordre', name='suite_modifier_ordre'),

    
)
