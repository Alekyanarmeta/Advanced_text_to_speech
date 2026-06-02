# Advanced Text to Speech Application

A sophisticated text-to-speech application with emotion detection, voice customization, and advanced settings management.

## Features

- Natural-sounding speech using Google Text-to-Speech
- Emotion detection and appropriate voice modulation
- Multiple voice options with customizable settings
- Real-time speech rate and volume control
- Save speech as MP3 files
- Load text from files
- Persistent settings management
- Modern and intuitive user interface
- Emotion-based speech characteristics
- Settings customization for each emotion

## Installation Instructions

1. First, install Python 3.7 or higher if you haven't already.

2. Install the required dependencies by running:
   ```
   pip install -r requirements.txt
   ```

3. For Windows users, you might need to install the Microsoft Speech API:
   - Download and install the Microsoft Speech Platform Runtime
   - Add the Speech Platform to your system PATH

## Running the Application

1. Run the application using:
   ```
   python text_to_speech.py
   ```

2. Using the Application:
   - Enter text in the text area or load a text file
   - Select a voice from the dropdown menu
   - Adjust rate and volume using the sliders
   - Click "Speak" to hear the text
   - Use "Stop" to interrupt the speech
   - Use "Save Audio" to save the speech as an MP3 file
   - Use "Settings" to customize emotion parameters

## Advanced Features

### Emotion Settings
- Each emotion has customizable rate and volume settings
- Settings are saved between sessions
- Emotion detection based on text content
- Manual emotion selection available

### Voice Control
- Real-time rate adjustment (100-200)
- Volume control (0.0-1.0)
- Multiple voice options
- Voice selection persistence

### File Management
- Load text from files
- Save audio to custom locations
- Automatic file naming
- Support for various text formats

## Settings Management

The application saves your settings in a `tts_settings.json` file, including:
- Last used voice
- Custom emotion settings
- Output directory preferences
- Volume and rate preferences

## Troubleshooting

If you encounter issues:

1. Voice not working:
   - Check if Microsoft Speech Platform is installed
   - Verify system audio settings
   - Try selecting a different voice

2. File operations:
   - Ensure you have write permissions in the output directory
   - Check if the input file is not corrupted
   - Verify file path length (Windows has a 260-character limit)

3. Performance issues:
   - Close other applications using audio
   - Check system resources
   - Verify internet connection for gTTS features

## System Requirements

- Windows 10 or later
- Python 3.7 or higher
- 4GB RAM minimum
- Internet connection for gTTS features
- Audio output device

## License

This project is open-source and available under the MIT License.

## Contributing

Feel free to submit issues and enhancement requests! 