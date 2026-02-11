"""
Definition of views.
"""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.http import HttpRequest
from django.template import RequestContext
import datetime
from django.http import HttpResponse
from rest_framework import status
from api.models import *
from app.forms import *
import json


def authentification(request):

    if request.method == 'POST':

        form = AuthentificationFormulaire(request.POST)
        if form.is_valid():

            utilisateur = form.cleaned_data['utilisateur']
            motDePasse = form.cleaned_data['motDePasse']
            login(request,form.user)
            return redirect('/')
    else:
        form = AuthentificationFormulaire()
    return render(request,'app/login.html',locals())
 
def deconnexion(request):

       logout(request)
       return redirect('/auth/')

@login_required(login_url='/auth/')
def tableau_bord(request):
    """Renders the home page."""
    assert isinstance(request, HttpRequest)

    current_user = request.user
    current_profil = Profil.objects.get(user=current_user)
    tests = Test.objects.filter(profil = current_profil)
    nombreTests = tests.count()
    suites = Suite.objects.filter(profil = current_profil)
    nombreSuites = suites.count()

    return render(
        request,
        'app/index.html',
        context_instance = RequestContext(request,
        {
            'title':'Tableau de bord',
            'year': datetime.datetime.now().year,
            'nombreTests':nombreTests,
            'nombreSuites':nombreSuites,
        })
    )

@login_required
def tests(request):
    """Retourne la liste des tests"""
    assert isinstance(request, HttpRequest)  
    runs = [] 
    current_user = request.user
    current_profil = Profil.objects.get(user=current_user)

    tests = Test.objects.filter(profil = current_profil)
    
    for test in tests:
        test.run = test.obtenirDernierRun()


    return render(request, 'app/tests.html',  context_instance = RequestContext(request,
        {
            'title':'Liste des tests',
            'year': datetime.datetime.now().year,
            'tests':tests
        })
    )

@login_required
def test_detail(request,id):
    """Retourne le detail d un test"""
    assert isinstance(request, HttpRequest)
    current_user = request.user
    current_profil = Profil.objects.get(user=current_user) 

   # test = Test.objects.get(id=id,profil=current_profil)

    test = get_object_or_404(Test, id=id,profil=current_profil)
    
    test.scenario.obtenirEtapes()

    test.obtenirRuns(5)

    numero = 0
    data = []
    for run in reversed(test.runs):
        if run.tps_execution is not None:
            numero = numero + 1
            foo = []
            foo.append(numero)
            foo.append(int(float(run.tps_execution)))
            data.append(foo)

          
    test.dataGraph = json.dumps(data);

    return render(request, 'app/test_detail.html',  context_instance = RequestContext(request,
    {
        'title':"Detail d'un test",
        'year': datetime.datetime.now().year,
        'test':test
    })
    )

@login_required
def test_modification(request,id):
    """Retourne le detail d un test pour modification"""
    assert isinstance(request, HttpRequest)
    current_user = request.user
    current_profil = Profil.objects.get(user=current_user) 
    test = get_object_or_404(Test, id=id,profil=current_profil)
    test.scenario.obtenirEtapes()

    return render(request, 'app/test_modification.html',  context_instance = RequestContext(request,
    {
        'title':"Modification d'un test",
        'year': datetime.datetime.now().year,
        'test':test
    })
    )

@login_required
def test_creation(request):
    """Retourne la page pour la creation d un test"""

    return render(request, 'app/test_creation.html',  context_instance = RequestContext(request,
    {
        'title':"Creation d'un test",
        'year': datetime.datetime.now().year
    })
    )


@login_required
def test_run_detail(request,id):
    """Retourne le detail d un run"""
    assert isinstance(request, HttpRequest)
    current_user = request.user
    current_profil = Profil.objects.get(user=current_user) 

    run = get_object_or_404(Run, id=id)
    
    if run.test.profil != current_profil:
        raise Http404("Impossible de trouver le test associé")

    run.obtenirEtapes()
    run.test.obtenirRuns(5)

    for rund in run.test.runs:
        if rund.id == run.id:
            rund.selectionne = True


    return render(request, 'app/test_run_detail.html',  context_instance = RequestContext(request,
    {
        'title':"Detail d'une execution de test",
        'year': datetime.datetime.now().year,
        'run': run
    })
    )

@login_required
def suites(request):
    """Retourne la liste des suites"""

    if request.method == 'POST':
        current_user = request.user
        current_profil = Profil.objects.get(user=current_user)
        titre = request.POST.get('titre')
        response_data = {}
        suite = Suite(profil=current_profil, titre=titre, valide=False)
        suite.save()
        response_data["id"] = suite.id;

        return HttpResponse(
                    json.dumps(response_data),
                    content_type="application/json"
                )
    elif request.method == 'GET':
        assert isinstance(request, HttpRequest)  
        suites = [] 
        current_user = request.user
        current_profil = Profil.objects.get(user=current_user)

        suites = Suite.objects.filter(profil = current_profil)

        return render(request, 'app/suites.html',  context_instance = RequestContext(request,
            {
                'title':'Liste des suites',
                'year': datetime.datetime.now().year,
                'suites':suites
            })
    )

@login_required
def suite_detail(request,id):
    """Retourne le detail d'une suite"""

    current_user = request.user
    current_profil = Profil.objects.get(user=current_user) 
    suite = get_object_or_404(Suite, id=id,profil=current_profil)




    tests = Test.objects.filter(profil = current_profil)

    for test in tests:
        if suite.tests.filter(id=test.id).count() > 0:
            test.estPresent = True



    return render(request, 'app/suite_detail.html',  context_instance = RequestContext(request,
    {
        'title':"Detail d'une suite",
        'year': datetime.datetime.now().year,
        'suite':suite,
        'tests':tests
    })
    )
 
@login_required
def suite_ajouter_tests(request):
    """Ajout de tests dans une suite"""
    if request.method == 'POST':
        current_user = request.user
        current_profil = Profil.objects.get(user=current_user) 
        idSuite = request.POST.get('idSuite')
        tests = request.POST.getlist('tests[]')
        suiteTestsId = []
        suite = Suite.objects.get(id=idSuite,profil=current_profil)

        for suiteTest in SuiteTests.objects.filter(suite=suite):
            suiteTestsId.append(suiteTest.test.id)
            if str(suiteTest.test.id) not in tests:
                suiteTest.delete()

        nombreTest = len(suiteTestsId)

        for idTest in tests:
            if int(idTest) not in suiteTestsId:
                nombreTest= nombreTest+1
                test = Test.objects.get(id=idTest)
                foo = SuiteTests(suite=suite,test=test,numero=nombreTest)
                foo.save()       
     
        response_data = {}
        response_data["idSuite"] = suite.id;

        return HttpResponse(
                    json.dumps(response_data),
                    content_type="application/json"
                )
        

@login_required
def suite_supprimer(request):

    if request.method == 'POST':
        current_user = request.user
        current_profil = Profil.objects.get(user=current_user) 
        idSuite = request.POST.get('idSuite')
        suite = get_object_or_404(Suite, id=idSuite,profil=current_profil)
        suite.delete()
        return HttpResponse(status=status.HTTP_204_NO_CONTENT)

@login_required
def suite_modifier_ordre(request):

    if request.method == 'POST':
        current_user = request.user
        current_profil = Profil.objects.get(user=current_user) 
        idSuite = request.POST.get('idSuite')
        suite = get_object_or_404(Suite, id=idSuite,profil=current_profil)
        ordre = request.POST.getlist('tests',False)
        indx = 0
        while 'tests['+str(indx)+'][id]' in request.POST:
            idTest = request.POST.get('tests['+str(indx)+'][id]')
            test = Test.objects.get(id=idTest)
            foo = SuiteTests.objects.get(suite__id=idSuite,test__id=idTest)
            foo.numero = indx + 1
            foo.save()
            indx = indx +1 
            response_data= {}
            response_data["id"] = idSuite;

        return HttpResponse(
                    json.dumps(response_data),
                    content_type="application/json"
                )