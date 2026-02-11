from django.db import models
from django.contrib.auth.models import User
import re
import datetime
import hashlib


class Profil(models.Model):
    user = models.OneToOneField(User)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    nb_run = models.IntegerField()
    api_key = models.CharField(max_length=100)

    def genererApiKey(self):
        id_bytes = str(self.user.id).encode('utf-8')
        date_bytes = str(datetime.datetime.utcnow()).encode('utf-8')
        self.api_key = hashlib.sha224(id_bytes + date_bytes).hexdigest()

class Test(models.Model):
    profil = models.ForeignKey(Profil,null=True)
    scenario = models.OneToOneField('Scenario',null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    titre = models.CharField(max_length=50)

    class Meta:
        ordering = ('suitetests__numero',)

    def loadFromRecord(self,dataJson):
        if dataJson is not None:
           self.titre = dataJson["title"]
           scenar = Scenario()

           scenar.url_depart = dataJson["startUrl"]
           scenar.script_json = dataJson
           scenar.etapes= []
           for etape in dataJson["steps"]:
               etap = Etape.creer()
               etap.cible = etape["target"]          
               etap.commande = etape["command"]
               etap.sequence = etape["sequence"]
               etap.valeur = etape["value"]
               scenar.etapes.append(etap)

        self.scenario = scenar

    def obtenirRuns(self,nombre):
        if nombre > 0:
            self.runs = Run.objects.filter(test=self).order_by('-date_execution')[:nombre]
        else:
            self.runs = Run.objects.filter(test=self).order_by('-date_execution')

    def obtenirDernierRun(self):
         return Run.objects.filter(test=self).order_by('-date_execution').first()

    def enregistrerScenario(self):
         self.scenario.save()
         self.scenario = self.scenario
         
         #self.scenario.refresh_from_db()

    def creer_run(self, sortie):
        self.run = Run()
        self.run.scenario = self.scenario
        expr = '(test_\w+).*(ok|fail|error)'
        #expr_tps = 'in (\d+[.]\d+)s'
        expr_tps = 'in (\d+)'
        resultats = re.findall(expr, sortie, re.IGNORECASE) 
        tps_exec = re.search(expr_tps, sortie)
        if tps_exec != None :
            self.run.tps_execution =  tps_exec.group(1)
        numseq = 0 
        for groupe in resultats:
            setattr(self.run.scenario.etapes[numseq], 'resultat', groupe[1])
            numseq += 1 
        self.run.valider()
    
    def enregistrer_run(self):
        self.run.test = self
        self.run.save() 
        self.run.enregistrer_etapes()

class Suite(models.Model):
    profil = models.ForeignKey(Profil)
    titre = models.CharField(max_length=128, null=True)
    tests = models.ManyToManyField(Test, through='SuiteTests')
    valide = models.BooleanField()


class SuiteTests(models.Model):
    numero = models.PositiveIntegerField()
    suite = models.ForeignKey(Suite)
    test = models.ForeignKey(Test)
    class Meta:
        ordering = ('numero',)

class Scenario(models.Model):
    url_depart = models.CharField(max_length=250)
    script_json = models.TextField(null=True)
    script_pyt = models.TextField(null=True)
    defaut = models.BooleanField(default=True)
    etapes = []

    #def __init__(self,*args, **kwargs ) :
    #    super(Scenario, self).__init__(*args, **kwargs)
    #    self.etapes = []

    def enregistrerEtapes(self):
        for etape in self.etapes:
            etape.scenario = self
            etape.save()
    
    def obtenirEtapes(self):
        self.etapes = list(Etape.objects.filter(scenario=self))
    
    @classmethod
    def creer(cls):
        scenario = cls()
        return scenario

class Etape(models.Model):
    scenario = models.ForeignKey(Scenario)
    cible = models.CharField(max_length=250)
    commande = models.CharField(max_length=50, null=True)
    valeur = models.CharField(max_length=250 ,null=True)
    sequence = models.IntegerField()
    resultat=""
    @classmethod
    def creer(cls):
        etape = cls()
        return etape
    
    #def __init__(self,*args, **kwargs ) :
    #    super(Etape, self).__init__(*args, **kwargs)
    #    self.resultat = ""
    #    self.valide = False



class Run(models.Model):
    test = models.ForeignKey(Test)
    scenario = models.ForeignKey(Scenario)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_execution = models.DateTimeField(auto_now_add=True,null=True)
    valide = models.BooleanField()
    tps_execution = models.CharField(max_length=50, null = True)

    def valider(self): 
        self.valide = True
        for etape in self.scenario.etapes:
            if etape.resultat != "ok":
                self.valide = False
                break
    
    def enregistrer_etapes(self): 
        for etape in self.scenario.etapes:
            etape_run = EtapeRun()
            etape_run.etape = etape
            etape_run.run = self
            etape_run.valide = etape.resultat == "ok"
            etape_run.save()

    def obtenirEtapes(self):
        self.scenario.obtenirEtapes()
        for etape in self.scenario.etapes:
            etapeRun = EtapeRun.objects.get(etape=etape,run=self)
            etape.valide = etapeRun.valide
            etape.resultat = etapeRun.resultat

class EtapeRun(models.Model):
    etape = models.ForeignKey(Etape)
    run = models.ForeignKey(Run)
    valide = models.BooleanField()
    resultat = models.CharField(max_length=250,null = True)
