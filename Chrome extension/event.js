var dCommands = {};

dCommands['mouseup'] = 'click';
dCommands['change'] = 'assign';
dCommands['keydown'] = 'touche';


$(document).on("change mouseup keydown", function (e) {
	
	if (typeof event.keyCode != 'number' || event.keyCode <= 46)
	{
	var pathCss = createStep(e);
	chrome.runtime.sendMessage({method:"recordStep",step:pathCss ,url:window.location.href});
	}
});

function createStep(event) {
	var step ={};
	var pathCss =$(event.target).getPath();
	step.target = pathCss;
	step.command = dCommands[event.type];

	if (event.type=='keydown')		
		step.value = event.keyCode;
	else if(event.type == 'change')
		step.value = event.target.value;
	else
		step.value = '';
	return step;
}

jQuery.fn.extend({
	getPath: function( path ) {
		if ( typeof path == 'undefined' ) path = '';

		var id    = this.attr('id'),
		    class1 = this.attr('class');
			
		if (typeof id != 'undefined')
			return '#' + id+path;
		
		if ( this.is('html') )
			return 'html' + path;
	
		var cur = this.get(0).nodeName.toLowerCase();
		
		if ( typeof id != 'undefined' )
			cur += '#' + id;
		
		// if ( typeof class1 != 'undefined')
			// cur += '.' + class1.split(/[\s\n]+/).join('.');
		
		if ($(this).parent().children().length > 1)
			cur+=':nth-child('+($(this).index()+1)+')';

		return this.parent().getPath( ' > ' + cur + path );
	}
});