<?php
// Runs only a reviewed class definition from an isolated copy. No WordPress boot.
define('ABSPATH', __DIR__);
function __($text, $domain = '') { return $text; }
require __DIR__ . '/../artifacts/private/reference/lead-contract.php';
echo json_encode(Opportunity_Core_Leads::form_types(), JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR);
