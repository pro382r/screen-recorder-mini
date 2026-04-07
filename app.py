import streamlit as st
import streamlit.components.v1 as components

# পেজ কনফিগারেশন
st.set_page_config(page_title="Screen Recorder", layout="wide")

# টাইটেল (Streamlit native)
st.title("Streamlit Screen Recorder")

# আপনার দেওয়া HTML/JS কোডটি এখানে স্ট্রিং হিসেবে রাখা হয়েছে
recorder_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body {
            background-color: #0c1232;
            font-family: 'Inter', sans-serif;
            color: white;
            display: flex;
            justify-content: center;
            padding: 1rem;
        }
        .container {
            max-width: 800px;
            width: 100%;
            background-color: #0c1232;
            text-align: center;
        }
        #video-preview {
            width: 100%;
            max-height: 400px;
            border-radius: 1rem;
            margin-bottom: 1.5rem;
            border: 2px solid #3b82f6;
            background-color: #000;
        }
        .btn {
            padding: 0.75rem 2rem;
            border-radius: 9999px;
            font-weight: 600;
            color: white;
            transition: all 0.2s;
        }
        .btn-green { background-color: #10b981; }
        .btn-red { background-color: #ef4444; }
        .btn-blue { background-color: #3b82f6; }
        .btn:disabled { background-color: #4b5563; cursor: not-allowed; }
    </style>
</head>
<body>
    <div class="container">
        <video id="video-preview" autoplay playsinline muted></video>

        <div class="flex justify-center gap-6 mb-6">
            <label class="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" id="systemAudioCheckbox" class="w-4 h-4"> <span>System Audio</span>
            </label>
            <label class="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" id="micAudioCheckbox" class="w-4 h-4"> <span>Microphone</span>
            </label>
        </div>

        <div class="flex flex-wrap justify-center gap-4 mb-6">
            <button id="startButton" class="btn btn-green">Start</button>
            <button id="pauseButton" class="btn btn-blue" disabled>Pause</button>
            <button id="stopButton" class="btn btn-red" disabled>Stop</button>
        </div>

        <p id="status" class="text-sm text-gray-400">Select options and click Start</p>

        <div id="download-area" class="mt-6 hidden">
            <a id="download-link" href="#" download="recording.webm" class="text-blue-400 underline font-bold">
                Download Recording
            </a>
        </div>
    </div>

    <script>
        const videoPreview = document.getElementById('video-preview');
        const startButton = document.getElementById('startButton');
        const pauseButton = document.getElementById('pauseButton');
        const stopButton = document.getElementById('stopButton');
        const systemAudioCheckbox = document.getElementById('systemAudioCheckbox');
        const micAudioCheckbox = document.getElementById('micAudioCheckbox');
        const statusText = document.getElementById('status');
        const downloadArea = document.getElementById('download-area');
        const downloadLink = document.getElementById('download-link');

        let mediaRecorder, recordedChunks = [], stream, audioContext, micStream, micAudioTrack;

        const startRecording = async () => {
            recordedChunks = [];
            if (!systemAudioCheckbox.checked && !micAudioCheckbox.checked) {
                alert("Please select at least one audio source.");
                return;
            }

            try {
                const displayStream = await navigator.mediaDevices.getDisplayMedia({
                    video: true,
                    audio: systemAudioCheckbox.checked
                });

                const videoTrack = displayStream.getVideoTracks()[0];
                const audioTracks = [];

                if (systemAudioCheckbox.checked && displayStream.getAudioTracks().length > 0) {
                    audioTracks.push(displayStream.getAudioTracks()[0]);
                }

                if (micAudioCheckbox.checked) {
                    micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
                    micAudioTrack = micStream.getAudioTracks()[0];
                    audioTracks.push(micAudioTrack);
                }

                videoPreview.srcObject = displayStream;
                videoPreview.muted = true;

                if (audioTracks.length > 0) {
                    audioContext = new (window.AudioContext || window.webkitAudioContext)();
                    const dest = audioContext.createMediaStreamDestination();
                    const gainNode = audioContext.createGain();
                    gainNode.gain.value = 1.0;
                    gainNode.connect(dest);

                    audioTracks.forEach(track => {
                        audioContext.createMediaStreamSource(new MediaStream([track])).connect(gainNode);
                    });
                    stream = new MediaStream([videoTrack, dest.stream.getAudioTracks()[0]]);
                } else {
                    stream = new MediaStream([videoTrack]);
                }

                mediaRecorder = new MediaRecorder(stream, { mimeType: 'video/webm; codecs=vp9' });
                mediaRecorder.ondataavailable = (e) => e.data.size > 0 && recordedChunks.push(e.data);
                
                mediaRecorder.onstop = () => {
                    const blob = new Blob(recordedChunks, { type: 'video/webm' });
                    const url = URL.createObjectURL(blob);
                    downloadLink.href = url;
                    videoPreview.srcObject = null;
                    videoPreview.src = url;
                    videoPreview.controls = true;
                    videoPreview.muted = false;
                    downloadArea.classList.remove('hidden');
                    statusText.textContent = "Finished!";
                    stream.getTracks().forEach(t => t.stop());
                };

                videoTrack.onended = () => stopRecording();
                mediaRecorder.start();

                startButton.disabled = true;
                pauseButton.disabled = false;
                stopButton.disabled = false;
                statusText.textContent = "Recording...";

            } catch (err) {
                console.error(err);
                statusText.textContent = "Error: " + err.message;
            }
        };

        const stopRecording = () => {
            if (mediaRecorder && mediaRecorder.state !== 'inactive') {
                mediaRecorder.stop();
                startButton.disabled = false;
                pauseButton.disabled = true;
                stopButton.disabled = true;
            }
        };

        const togglePause = () => {
            if (mediaRecorder.state === 'recording') {
                mediaRecorder.pause();
                pauseButton.textContent = 'Resume';
            } else {
                mediaRecorder.resume();
                pauseButton.textContent = 'Pause';
            }
        };

        startButton.onclick = startRecording;
        stopButton.onclick = stopRecording;
        pauseButton.onclick = togglePause;
    </script>
</body>
</html>
"""
components.html(recorder_html, height=800, scrolling=False)
