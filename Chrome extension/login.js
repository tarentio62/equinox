
$( document ).ready(function() {
	getCookies("http://localhost:52770", "sessionid", function(cookie) {
		
		if (cookie)
		{
			$(location).attr('href', 'popup.html');
		}
		   
	});
		
	
	$( "#bConnexion" ).click(function() {
		
		
		 $.ajax({
            url: "http://localhost:52770/api/auth/",
            type: "POST",
            data: {
                utilisateur: $("#utilisateur").val(),
                motDePasse: $("#motDePasse").val()
            },
            dataType: "JSON"
        }).always(function (jqXHR) {
			if (jqXHR.status == 200)
			{
				//chrome.cookies.remove({"url": "http://localhost:52770", "name": "csrftoken"}, function(deleted_cookie) { console.log(deleted_cookie); });
				$(location).attr('href', 'popup.html')
			}
			else
			{
				console.log("Erreur !");
			}
				
		});
			
	});
	
});

function getCookies(domain, name, callback) {
    chrome.cookies.get({"url": domain, "name": name}, function(cookie) {
        if(callback) {
            callback(cookie);
        }
    });
}

