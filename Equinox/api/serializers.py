from rest_framework import serializers
from api.models import *


class TestSerializer(serializers.ModelSerializer):

    class Meta:
        model = Test
        fields = ('id','titre', 'date_creation', 'date_modification')

class EtapeSerializer(serializers.ModelSerializer):
        
    class Meta:
        model = Etape
        fields = ('id','cible', 'commande', 'valeur', 'sequence', 'resultat')

class ScenarioSerializer(serializers.ModelSerializer):
    
    etapes = EtapeSerializer(many=True)
    
    class Meta:
        model = Scenario
        fields = ('id', 'url_depart', 'etapes')

class RunSerializer(serializers.ModelSerializer):

    scenario = ScenarioSerializer()

    class Meta:
        model = Run
        fields = ('id','date_creation', 'date_execution', 'valide', 'scenario')
  