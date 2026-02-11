from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.renderers import JSONRenderer
from django.http import JsonResponse

from django.contrib.auth import authenticate, login, logout

from api.models import *
from api.serializers import *
from api.SeleniumBuilder import *
import json
import sys
from io import StringIO
import contextlib
from django.core.management import call_command
from django.http import HttpResponse
from builtins import setattr
from django.db import transaction


@api_view(['POST','DELETE'])
def authentification(request):
    """
    Authentification d'un utlisateur
    """
    if request.method == 'POST':
        data = request.data
        username = data['utilisateur']
        password = data['motDePasse']
        user = authenticate(username=username, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                return Response(status=status.HTTP_200_OK)
            else:
                 return Response(status=status.HTTP_401_UNAUTHORIZED)
 
        else:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
    elif request.method == 'DELETE':
        logout(request)
        return Response(status=status.HTTP_200_OK)

@api_view(['GET', 'POST','DELETE'])
def test_list(request):
    """
    Liste de tous les tests, ou creer un nouveau test
    """
    if request.method == 'GET':
        tests = Test.objects.all()
        serializer = TestSerializer(tests, many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)

    elif request.method == 'POST':
        serializer = TestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(
                serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        tests = Test.objects.all().delete()
        return Response(status=status.HTTP_200_OK)

@api_view(['POST'])
def extension_test_creation(request):
    """
    Creer un nouveau test depuis un enregistrement json de l'extension
    """ 
    if request.method == 'POST':

        if request.user.is_authenticated():
            current_user = request.user

            body_unicode = request.body.decode('utf-8')
            data = json.loads(body_unicode)

        
            test = Test()
            try:
                test.profil = Profil.objects.get(user=current_user)
            except:
            #Creation du profil si il existe pas
                test.profil = Profil()
                test.profil.user = current_user
                test.profil.nb_run = 0
                test.profil.genererApiKey()
                test.profil.save()

            test.loadFromRecord(data)

            fichierPyt = SeleniumBuilder(test.scenario).obtenir_script()
            test.scenario.script_pyt = fichierPyt   

            test.enregistrerScenario()
           
            test.scenario.enregistrerEtapes()   
            #scenar = test.scenario
            #test.scenario = scenar

            #test.scenario = test.scenario
            test.save()
            testSerializ = TestSerializer(test)

            return Response(testSerializ.data,status=status.HTTP_201_CREATED)
        else:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
    else:
        return Response(status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'DELETE'])
def test_detail(request, pk):
    """
    Get, udpate, ou delete un test specifique
    """
    try:
        test = Test.objects.get(pk=pk)
    except Test.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = TestSerializer(test)
        return Response(serializer.data)

    elif request.method == 'DELETE':
        test.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET'])
def test_execute(request, pk):
    """
    Execute un test specifique
    """
    try:
        test = Test.objects.get(pk=pk)
        test.scenario.obtenirEtapes()
    except Test.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        #fichierPyt = SeleniumBuilder(scenario).obtenir_script()
        codeOut = StringIO()
        codeErr = StringIO()
        sys.stdout = codeOut
        sys.stderr = codeErr
        exec(test.scenario.script_pyt)
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
        sortie = codeOut.getvalue()
        sortie += codeErr.getvalue()
        #test.scenario_def.creer_run(sortie)


        
        test.creer_run(sortie)
        test.enregistrer_run()

       

        serializer = RunSerializer(test.run)
      
    return Response(serializer.data)

@api_view(['POST'])
def test_modification(request,pk):

    if request.user.is_authenticated():
        current_user = request.user
        body_unicode = request.body.decode('utf-8')
        data = json.loads(body_unicode)
        
        test = Test.objects.get(id=pk)
        
        test.scenario = None
        test.save()

        test.loadFromRecord(data)
        fichierPyt = SeleniumBuilder(test.scenario).obtenir_script()
        test.scenario.script_pyt = fichierPyt   
        test.enregistrerScenario()
           
        test.scenario.enregistrerEtapes()
        #scenar = test.scenario
        #test.scenario = scenar

        test.scenario = test.scenario
        test.save()
        testSerializ = TestSerializer(test)
     
        return Response(testSerializ.data,status=status.HTTP_201_CREATED)
       


def result_to_array(str):
    """
    Retourne un resultat avec des \n en list 
    """
    out = []
    buff = []
    for c in str:
        if c == '\n':
            out.append(''.join(buff))
            buff = []
        else:
            buff.append(c)
    else:
        if buff:
           out.append(''.join(buff))   
    return out