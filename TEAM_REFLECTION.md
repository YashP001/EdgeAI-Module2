# Team reflection and responsibility record

Team 4 - EdgeX. Names and responsibility areas below were supplied by the team.

| Member | Responsibility area | Work described by the team |
|---|---|---|
| Priyanshi Gupta | Setup and Communication | ESP32-S3 setup, Arduino IDE and USB-port configuration, Python/board communication, and audio transfer-rate tests for float32, int16 and int8. |
| Swayam Goyal | Audio Streaming and Storage | Sampling-rate and format selection, Python-to-board audio streaming, and permanent recording storage tests. |
| Yash Bhalotia | Feature Extraction and Coding | Board log-mel extraction, the equivalent Python implementation, output comparison and real-time processing measurements. |
| Yash Purwar | Testing, Validation and Reporting | Packet/frame accounting, loss detection, labelled dataset/data card, laptop/board feature comparison, classifier evaluation and reporting. |

## Responsibilities mapped to the missions

This mapping follows the team's stated responsibility areas. It does not invent a rotation of roles or unreported supporting work.

| Mission | Reported responsibility |
|---|---|
| 1 - The pipe | Priyanshi Gupta: setup, communication and transfer-rate measurements. |
| 2 - Sampling, quantisation and storage | Swayam Goyal: audio representation, streaming and persistent storage. |
| 3 - Features on the board | Yash Bhalotia: board/Python feature implementation, comparison and timing. |
| 4 - Nothing lost | Yash Purwar: packet/frame accounting, loss validation, dataset and data card. |
| 5 - Laptop vs board | Yash Purwar: feature comparison, classifier evaluation and reporting; Yash Bhalotia's reported implementation/comparison area also supports the feature work. |

## Team-reported predictions

Before testing, the team expected smaller types such as int8 to transmit fewer bytes than float32. The team also expected numerical differences between Python and ESP32-S3 features. These are the team's reported expectations; the separate experiment prediction files contain the assistant's earlier forecasts and calculated bounds.

## Team-reported learning

The team learned the importance of debugging hardware-software communication, checking data integrity, and validating an embedded implementation against Python reference calculations.

## LLM assistance disclosure

The assistant prepared and edited Python and board code, ran measurements using the connected board, diagnosed observed failures, generated analysis/plots and drafted the records. Team members operated physical connections and Arduino uploads during setup, supplied their responsibility/reflection statement, and are responsible for understanding and demonstrating the final workflow. Instructor audio generation and the speech pool were not edited. Measured failures are preserved; no accuracy, hardware result, prediction timestamp or role rotation was fabricated.

Each member should be able to explain the complete five-mission workflow and answer changed-number questions; this report does not claim that an oral assessment has already been completed.
