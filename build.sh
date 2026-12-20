#!/bin/bash

go mod init ascii_art
go get modernc.org/sqlite
go get golang.org/x/term

CGO_ENABLED=0 go build -ldflags="-s -w" -o ascii_art_viewer main.go
