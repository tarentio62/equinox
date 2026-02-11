
var record = {}
var urlEqui = "http://localhost:52770/";

$( document ).ready(function() {

chrome.runtime.sendMessage({method:"recordStat",record: '?'},StatRecord);

$( "#btnRecord" ).click(function() {
	StatRecord(true);
	chrome.runtime.sendMessage({method:"recordStat",record: true});
});

$( "#btnStopRecord" ).click(function() {
	chrome.runtime.sendMessage({method:"recordStat",record: false},BackRecorder);
});


$("#bEnregistrer").click(function () {

    record.title = $("#title").val();
     
    $.ajax({
        url: urlEqui+"api/extension/",
        type: "POST",
        data:JSON.stringify(record), 
        dataType: "JSON"  
    }).done(function (data) {
        if (data != undefined)
        {
            console.log(data);
            StatRecord(false);
            chrome.runtime.sendMessage({ method: "navigate", url: urlEqui + "tests/" + data.id });
        }
        else
        {
            alert('Erreur lors de l enregistrement');
        }
    })
    });
});

function BackRecorder(response){

	$("#dvEnregistrement").hide();
	$("#dvEnregistrementTermine").show();
	record = response;
	//$( "#btnStopRecord" ).hide();
	//$( "#btnRecord" ).show();
	
}

function StatRecord(response){
	
	if (response==true)
	{
		$( "#btnRecord" ).hide();
		$( "#btnStopRecord" ).show();
		//$("#jsonRecord").text('Enregitsrement en cours...');
	}
	else
	{
	    $("#dvEnregistrement").show();
	    $("#dvEnregistrementTermine").hide();
		$( "#btnStopRecord" ).hide();
		$( "#btnRecord" ).show();
		//$("#jsonRecord").text('');

	}
	
}