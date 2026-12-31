# Scripts

### Documentation for `scripts/journey_video.py`

#### Purpose

The script `journey_video.py` is part of a larger system that automates the creation, validation, and analysis of video content used in regression testing scenarios. Specifically, this script handles the recording, processing, and verification of video files generated during test runs.

#### How It Works

1. **Recording Chapters**: The script records chapters or segments of the video based on timestamps.
2. **Processing Video**: It processes the recorded video to generate audio, normalize chapter boundaries, and post-process the video content.
3. **Validation**: Finally, it validates the generated video against predefined criteria.

#### Key Components

1. **Recording Chapters**
   - `_record_chapters`: This function records chapters of the video based on timestamps provided by the test suite.
   - `generate_audio`: Generates audio from the recorded video segments.
   - `normalize_chapter`: Normalizes chapter boundaries to ensure consistency and accuracy.
   - `postprocess`: Post-processes the video content, including generating captions in SRT and VTT formats.

2. **Processing Video**
   - `_duration`: Calculates the duration of the video or audio segment.
   - `_run`: Executes external commands (e.g., FFmpeg) to process the video/audio files.
   - `_free_port`: Finds a free port for network communication if needed.
   - `_wait_health`: Waits until a service is healthy before proceeding.

3. **Validation**
   - `_frame_hash`: Computes an MD5 hash of a frame in the video to ensure its integrity.
   - `_probe`: Executes external commands (e.g., FFmpeg) to probe and analyze the video file.
   - `main`: The main function that orchestrates the recording, processing, and validation steps.

#### Integration with Other Scripts

1. **`scripts/prepare_regression_demo.py`**
   - This script prepares a regression demo by running test suites and generating necessary artifacts.
   - It calls `run_suite` from `evals/runner.py`, which in turn uses `journey_video.py` to handle video recording and processing.

2. **`scripts/run_suite.py`**
   - This script runs the test suite and generates results.
   - It also uses `journey_video.py` for similar purposes as described above.

3. **`scripts/validate_markdown.py`**
   - Validates Markdown files, which might contain metadata or instructions related to video processing.
   - Uses functions like `_validate_table` and `split_cells` from the same script.

4. **`scripts/probe_mcp.py` and `scripts/probe_target.py`**
   - These scripts handle network probing and target validation.
   - They use functions like `_recv` and `_send` for communication with external services.

5. **`scripts/verify_video.py`**
   - This script verifies the generated video files against predefined criteria.
   - It uses functions like `_frame_hash` and `_probe` to ensure the video meets quality standards.

#### Mermaid Diagram

```mermaid
graph TD;
    A[main] --> B[_record_chapters]
    B --> C[generate_audio]
    C --> D[normalize_chapter]
    D --> E[postprocess]
    E --> F[validate_video]
    F --> G[verify_video]
```

#### Diagram Explanation

- **A[main]**: The main function that starts the process.
- **B[_record_chapters]**: Records chapters of the video based on timestamps.
- **C[generate_audio]**: Generates audio from the recorded video segments.
- **D[normalize_chapter]**: Normalizes chapter boundaries to ensure consistency and accuracy.
- **E[postprocess]**: Post-processes the video content, including generating captions in SRT and VTT formats.
- **F[validate_video]**: Validates the processed video against predefined criteria.
- **G[verify_video]**: Verifies the generated video files against predefined quality standards.

#### Conclusion

The `journey_video.py` script plays a crucial role in automating the creation, processing, and validation of video content used in regression testing. It integrates seamlessly with other scripts to ensure that all necessary steps are performed accurately and efficiently. By leveraging external tools like FFmpeg for processing and validation, it ensures high-quality results that can be relied upon during test runs.

This documentation provides a comprehensive overview of the script's functionality, key components, and integration points within the broader codebase.