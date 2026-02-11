
function getCookies(domain, name, callback) {
    chrome.cookies.get({"url": domain, "name": name}, function(cookie) {
        if(callback) {
            callback(cookie);
        }
    });
}

getCookies("http://localhost:52770", "csrftoken", function(cookie) {
		
		if (cookie)
		{
		$.ajaxSetup({ 
			 beforeSend: function(xhr, settings) {
	
				 //if (!(/^http:.*/.test(settings.url) || /^https:.*/.test(settings.url))) {
					 // Only send the token to relative URLs i.e. locally.
					 xhr.setRequestHeader("X-CSRFToken",cookie.value);
					 console.log(cookie);
				// }
			 } 
		});

		}
		   
	});
	



$(document).ready(function () {

    $("#bDeconnexion").click(function () {

        $.ajax({
            url: "http://localhost:52770/api/auth/",
            type: "DELETE",
            data: {  
            },
            dataType: "JSON"
        }).always(function (jqXHR) {
            if (jqXHR.status == 200) {
                //chrome.cookies.remove({"url": "http://localhost:52770", "name": "csrftoken"}, function(deleted_cookie) { console.log(deleted_cookie); });
                $(location).attr('href', 'login.html')
            }
            else {
                console.log("Erreur !");
            }

        });

    });

});
