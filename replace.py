# call nssm.exe install a_scribe_realtime "%cd%\run_server.bat"
# call nssm.exe set a_scribe_realtime AppStdout "%cd%\logs\a_scribe_realtime_logs.log"
# call nssm.exe set a_scribe_realtime AppStderr "%cd%\logs\a_scribe_realtime_logs.log"
# call nssm set a_scribe_realtime AppRotateFiles 1
# call nssm set a_scribe_realtime AppRotateOnline 1
# call nssm set a_scribe_realtime AppRotateSeconds 86400
# call nssm set a_scribe_realtime AppRotateBytes 1048576
# call sc start a_scribe_realtime