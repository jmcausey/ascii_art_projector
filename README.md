# ascii_art_projector
	* retrieve ascii art, sanitize it, and view in terminal for screencast

# Goals
	* scrape https://asciiart.website/random.php
	* filter the data focused on just the art such as ART_EXAMPLE below
	* Create github action producing screencast video of terminal processing -  
		`cat RANDOM | pv -qL 30 | lolcat; sleep 3` 

# Future Goals
	* automate the handleing of the artifact video output:
		* publish to wiki.git
		* publish to youtube.com
		* publish to facebook.com
		* publish to asciinema.org



ART_EXAMPLE:
Jack-o'-lantern
            ,_   .-.
            \ `\/ '`
       _.--"|  |"--._
     .' /  /`--`\  \ '.
    /  ;  /\    /\  ;  \
   ;  |  /o_\  /o_\  |  ;
   |  |   |  /\  |   |  |
   ;  | /\; '--' ;/\ |  ;
    \  ;\ \/\/\/\/ /;  /
     '._\\_/\__/\_//_.'
jgs     `'--'--'--'`

