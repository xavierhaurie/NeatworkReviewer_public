# neat_work_reviewer
A Viewer/Reviewer tool for NeatWork water distribution network designs


## Background Map

The background, though not visible (it is hidden below an opaque rectangle),
is needed for the Qt Map widget to function. The map is served by a remote server, 
and we are entitled to 150,000 "tiles" per month (a tile is a 250 x 250 .png file)

We need to keep track of usage here: https://manage.thunderforest.com/dashboard. We're not
certain how the Map UI component would react if we reached our 150,000 limit. Possibly,
we'd have to get on a paid plan with the provider.

See their price list at https://www.thunderforest.com/pricing/

For a calculation of the number of tiles needed to serve the map of, say, Nicaragua
at a set range of zoom levels, you can go here: 
https://search.brave.com/search?q=how+much+storage+do+I+need+for+X%2FY%2FZ+format+PNG+tiles+to+cover+a+map+of+Nicaragua&source=web&summary=1&conversation=392f29aa34a2d9cda696f5

Serving a detailed map is not a trivial problem. However if we want to completely do away with 
a limited-usage free service like Thunderforest, we could set up a local http server which
responds to HTTP requests made to 127.0.0.1 (i.e. localhost) and always seves the same
plain square png image


## Logging

The lifecycle of the log file, neat_work_reviewer.log, is not managed by the application.
This means that the user must, periodically, delete the log file, especially because the
logging level is set to DEBUG. At some point when the application is stable enough the log
lovel will be set to INFO


## "Canonical Use Case" (or "Happy Path"):

1. Start the app by clicking on the .bat file in a file explorer window.
2. Expect a window to open, with a horizontal menu, where only the "Open" and 1.3. "Quit" items ar enabled.
4. Click "Open" and pick a .tpo file to load.
5. Expect to see the network represented by the .tpo file, fitting in the window.
6. Click "Clear".
7. Expect the network to disappear from the app.
8. Open the .tpo file again.
9. Move the map and change the zoom level, using the mouse.
10. Click "Fit map". 
11. Expect the map to be moved and zoomed so that it fits nicely in the app window.
12. Click "Set center" and enter a valid node name.
13. Expect the map to move and zoom so that the node in question and its close neighbors are visible.
14. Expect the node labels to be readable.
15. Attempt to set the center with an invalid node name and expect a popup saying the node name is not valid.
16. Click "Export to GIS".
17. Create a directory which will contain the GIS files.
18. Provide a "core" name. e.g. "Red 3".
19. Make sure there isn't a GIS software currently running and using files from that same directory.
21. Open your GIS sowftare. e.g. QGIS.
22. In QGIS, in the drop-down menu under "Layer", select "Data Source Manager".
23. In the "Vector Datasets" file input field, navigate to the directory created above.
24. Select all 10 files from that directory.
25. Click "Add".
26. Expect to see the network's nodes and pipes. No other information is visible (no labels, pop-up info, color-coded nodes, etc.).
27. Go back to the Reviewer.
28. Click "Improve design".
29. Accept the default Safety Factor (SF) value (1.2 at the time of writing).
30. Create a directory for the improved design(s) that you will create below.
31. Save the improved network. The filename should contain the letteres "SF". Only "improved" network should have "SF" in their filename.
33. Expect a dialog saying that the improved design was saved.
34. Open NeatWork-4 by double-clicking on its "run.bat" file.
35. Click File and in the drop-down menu select "Open Topograhy".
36. Navigate to the directory you created above.
37. Find the file with the name containing "SF" followed by the Safety Factor you provided above.
38. Expect to see populated node and pipes (arcs) lists.
30. Click "Topography" and select "Start Design" from the drop-down menu.
40. If you haven't done so already, make sure to populate the database. Contact us if you need instructions for that.
41. In the dialog, click "All" at the top of the list of Diameteres and the list of Orifices.
44. Click "Design".
45. Expect a popup dialog showing the design progress going all the way up to 100%.
46. Click "Close".
47. Close the resulting popup dialog.
48. In the "File" drop-down menu, click "Save" and select your improved design (the name containing both "SF" and the safety factor you gave it).
49. Click "Save" again.
50. Expect the NeatWork program to go back to displaying the node and arc lists.
51. In Reviewer, open the design file that NeatWork created in your improved 52. design directory, ending in ".dsg".
53. Expect to see a popup message saying that the design file was "automatically cleaned-up and saved".
54. Click Ok.
55. Go back to NeatWork. 
56. in the "File" menu, click "Open Ddesign".
57. Select the same .dsg file as above.
58. Click File->Save again (it seems redundant but it is not).
59. In the tabs just below the window menu, click "Simulations".
60. Click the "New Simulation" buttom.
61. Accept the default parameters by clicking "Run Simulation".
62. Expect a popup window showing the progress of the simulation.
63. Expect it to reach 100%.
64. close the dialog.
65. Go back to Reviewer.
66. Open the .sim file that was created by NeatWork in the directory you created above for the improved designs.
67. Expect to see the network, and no node labels containing "^", which is a reserved character used by the design improveent process only.
68. click the "View simulation results" menu item.
69. Expect 3 plots to appear: 
- the average and the 10th- and 90th-percentile flow at the faucets;
- the percentage of simulations where the flow at a given faucet was below the threshold parameter;
- histograms for the average and the 10th- and 90th-percentile flow at the faucets.
70. Interact with the plots (zoom, pan etc).
71. Expect to be able to use the functionality provided eby the plot windows.
72. Click "View simulation results" again.
73. Expect the plots to be replaced by three fresh plots presented as the first time you opened them. 
74. In the Reviewer main window, click "Quit".
75. Expect the main window and all three plot windows to close.
