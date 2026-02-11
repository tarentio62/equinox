var recording = {};
recording.steps = [];
var number = 0;
var bRecord = false;

$( document ).ready(function() {

if (!chrome.runtime) {
    // Chrome 20-21
    chrome.runtime = chrome.extension;
} else if(!chrome.runtime.onMessage) {
    // Chrome 22-25
    chrome.runtime.onMessage = chrome.extension.onMessage;
    chrome.runtime.sendMessage = chrome.extension.sendMessage;
    chrome.runtime.onConnect = chrome.extension.onConnect;
    chrome.runtime.connect = chrome.extension.connect;
}



});

chrome.runtime.onMessage.addListener(
  function(request, sender, sendResponse) {
	  
	  if (request.method == "recordStat")
	  {
		 if (request.record =='?')
			sendResponse(bRecord);	
		  
		bRecord = request.record;  
		
		if (!bRecord)
		{
			sendResponse(recording);
			razRecording();
		}
	  }
	  else if (request.method == "recordStep")
	  {
		 if (bRecord) {
		  if (!recording.startUrl)
		  {
			 recording.startUrl = request.url;
		  }
		 registerStep(request.step);
		 } 
	  }
	  else if (request.method == "navigate")
	  {


	          chrome.tabs.create({ 'url': request.url }, function (tab) {
	          });
	  }
		 
  });
  
  function registerStep(step) {
		number = number+1;
	   	step.sequence = number;
		recording.steps.push(step);		
  }
   
  function razRecording() {  
	recording = {};
	recording.steps = [];
	number =0; 
  }
  
  
