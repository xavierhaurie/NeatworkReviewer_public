# neat_work_reviewer
A Viewer/Reviewer tool for NeatWork

WE NEED A PROPER LICENSE


keep track of usage here: https://manage.thunderforest.com/dashboard, even though we are hiding the map with a rectangle

See their price list at https://www.thunderforest.com/pricing/

We are limited to 150,000 tiles per month for free. We need to periodically go back to 
https://manage.thunderforest.com/dashboard and when we reach that limit decide what to do 
about it. Maybe it fails gracefully and we need to do nothing (remember that the map is overlapped by 
an opaque rectangle so we don't care if the map updates don't happen or return a visible and
annoying warning)

For a calculation of the number of tiles needed to serve the map of Nicaragua at a set range of zoom levels, you can go here: https://search.brave.com/search?q=how+much+storage+do+I+need+for+X%2FY%2FZ+format+PNG+tiles+to+cover+a+map+of+Nicaragua&source=web&summary=1&conversation=392f29aa34a2d9cda696f5

Serving a detailed map is not a trivial problem. However if we want to completely do away with 
a limited-usage free service like Thunderforest, we could set up a local http server which
responds to HTTP requests made to 127.0.0.1 (i.e. localhost) and always seves the same
plain square png image

Logging. The lifecycle of the log file, NWReviewer.log, is not managed by the application.
This means that the user must, periodically, delete the log file, especially because the
logging level is set to DEBUG. At some point when the application is stable enough the log
lovel will be set to INFO
