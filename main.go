package main

import (
	"database/sql"
	"fmt"
	"math"
	"os"
	"os/signal"
	"strings"
	"syscall"
	"time"

	_ "modernc.org/sqlite"
	"golang.org/x/term"
)

const dbPath = "ascii_art.db"

type Artwork struct {
	ArtworkID string
	Title     string
}

func getTerminalWidth() int {
	width, _, err := term.GetSize(int(os.Stdout.Fd()))
	if err != nil || width <= 0 {
		return 80
	}
	return width
}

func getAllArtworks(database *sql.DB) []Artwork {
	rows, err := database.Query(`
		SELECT artwork_id, title 
		FROM artworks 
		WHERE artwork_id IS NOT NULL AND artwork_id != ''
		ORDER BY id ASC
	`)
	if err != nil {
		return nil
	}
	defer rows.Close()

	var artworks []Artwork
	for rows.Next() {
		var a Artwork
		if err := rows.Scan(&a.ArtworkID, &a.Title); err == nil {
			artworks = append(artworks, a)
		}
	}
	return artworks
}

func getAsciiArtByID(database *sql.DB, artworkID string) []string {
	if strings.TrimSpace(artworkID) == "" {
		return nil
	}

	rows, err := database.Query(`
		SELECT al.line_content 
		FROM art_lines al
		JOIN artworks a ON al.artwork_db_id = a.id
		WHERE a.artwork_id = ?
		ORDER BY al.line_number ASC
	`, artworkID)
	if err != nil {
		return nil
	}
	defer rows.Close()

	var lines []string
	for rows.Next() {
		var line string
		if err := rows.Scan(&line); err == nil {
			lines = append(lines, line)
		}
	}
	return lines
}

func centerArtLines(lines []string) []string {
	if len(lines) == 0 {
		return []string{}
	}

	termWidth := getTerminalWidth()
	maxLineLen := 0
	for _, l := range lines {
		if len(l) > maxLineLen {
			maxLineLen = len(l)
		}
	}

	leftMargin := (termWidth - maxLineLen) / 2
	if leftMargin < 0 {
		leftMargin = 0
	}
	indent := strings.Repeat(" ", leftMargin)

	centered := make([]string, len(lines))
	for i, l := range lines {
		centered[i] = indent + l
	}
	return centered
}

func getRainbowColor(i int, speed float64) string {
	red := int(math.Sin(speed*float64(i)+0)*127 + 128)
	green := int(math.Sin(speed*float64(i)+2*math.Pi/3)*127 + 128)
	blue := int(math.Sin(speed*float64(i)+4*math.Pi/3)*127 + 128)
	return fmt.Sprintf("\033[38;2;%d;%d;%dm", red, green, blue)
}

func printPvLolcat(lines []string, charsPerSec int) {
	var delay time.Duration
	if charsPerSec > 0 {
		delay = time.Second / time.Duration(charsPerSec)
	}

	colorIndex := 0
	for _, line := range lines {
		for _, char := range line {
			color := getRainbowColor(colorIndex, 0.1)
			fmt.Print(color + string(char))
			colorIndex++
			if delay > 0 {
				time.Sleep(delay)
			}
		}
		fmt.Print("\033[0m\n")
	}
}

func displayArt(database *sql.DB, artworkID, title string, rate int) bool {
	if artworkID == "" {
		return false
	}

	artLines := getAsciiArtByID(database, artworkID)
	if len(artLines) == 0 {
		fmt.Printf("No artwork found with Artwork ID: %s\n", artworkID)
		return false
	}

	centeredLines := centerArtLines(artLines)
	termWidth := getTerminalWidth()

	var fullOutput []string
	if title != "" {
		header := fmt.Sprintf("ID: %s | Title: %s", artworkID, title)
		pad := (termWidth - len(header)) / 2
		if pad < 0 {
			pad = 0
		}
		fullOutput = append(fullOutput, strings.Repeat(" ", pad)+header)
		fullOutput = append(fullOutput, strings.Repeat("=", termWidth))
	}

	fullOutput = append(fullOutput, centeredLines...)
	printPvLolcat(fullOutput, rate)
	return true
}

func scrollAllArtworks(database *sql.DB, delaySec time.Duration, rate int) {
	artworks := getAllArtworks(database)
	if len(artworks) == 0 {
		fmt.Println("No valid artworks with non-null IDs found in database.")
		return
	}

	// Handle graceful exit on Ctrl+C
	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, os.Interrupt, syscall.SIGTERM)

	go func() {
		<-sigChan
		fmt.Print("\033[0m\nScrolling stopped.\n")
		os.Exit(0)
	}()

	for {
		for _, art := range artworks {
			// Clear screen ANSI escape
			fmt.Print("\033[H\033[J")
			displayArt(database, art.ArtworkID, art.Title, rate)
			time.Sleep(delaySec)
		}
	}
}

func main() {
	// Driver name is "sqlite" for modernc.org/sqlite
	database, err := sql.Open("sqlite", dbPath)
	if err != nil {
		fmt.Printf("Error opening database: %v\n", err)
		return
	}
	defer database.Close()

	rate := 30

	if len(os.Args) > 1 {
		targetID := os.Args[1]
		displayArt(database, targetID, "", rate)
	} else {
		scrollAllArtworks(database, 2*time.Second, rate)
	}
}
