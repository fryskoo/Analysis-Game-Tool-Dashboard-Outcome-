# DEDA framework
1. **Project name, date, place:**
   Game Analytical Toolkit, 19/11/24

2. **Participants of the project:**
   Romina, Josphine, Rami, Nick, Neil

3. **What is the project about and what is its goal?**

   The Game Analytical Toolkit aims to measure and analyze player behavior in games using in-game data and biosignal measurements. Its goal is to inform game design decisions for third-year CMGT game design students at BUas, improving gameplay and user experience.


4. **What kind of data will you be using?**

| **Dataset:**              | **Source:**           | **Format:** | **Description:**                                                                                                         |
|---------------------------|-----------------------|-------------|-------------------------------------------------------------------------------------------------------------------------|
| **Webcam data**           | Openface             | .csv        | Data from webcam: action units (use these to map emotions), confidence.                                                 |
| **Eye tracker**           | Tobi eye tracker     | .csv        | Tobi Eye tracker data: (x,y) coordinate of screen.                                                                      |
| **Key Logging**           | OBS                  | .csv        | Mouse movement, mouse clicks, keys pressed.                                                                             |
| **Gameplay**              | OBS                  | .mkv        | Video recording of the screen.                                                                                          |
| **Accelerometer (ACC)**   | Empatica             | .csv        | Data from 3-axis accelerometer sensor in the range [-2g, 2g]. (sampled at 32 Hz)                                        |
| **Blood Volume Pulse (BVP)** | Empatica          | .csv        | The BVP is the Blood Volume Pulse. Data from photoplethysmograph (PPG). (sampled at 64 Hz)                              |
| **Electrodermal Activity (EDA)** | Empatica      | .csv        | The Electrodermal Activity (EDA) sensor measures skin electrical conductance changes. Sensor in μS. (sampled at 4 Hz)   |
| **Heart Rate (HR)**       | Empatica             | .csv        | "HR" stands for heart rate. It is a measure of the rate of cardiac cycles typically derived from electrical heart.       |
| **Inter-Beat Intervals (IBI)** | Empatica        | .csv        | The inter-beat interval (abbreviated as IBI) is the time interval between individual beats of the heart. Used to estimate instantaneous heart rate. (intermittent output with 1/64 second resolution) |
| **Temperature (TEMP)**    | Empatica             | .csv        | Stands for temperature. It refers to data collected from temperature sensors. Degrees on the Celsius (°C) scale (sampled at 4 Hz). |



5. **Who might be affected by the project?**
   - Game designers: They will gain insights to optimize their game design.
   - Players: Their gameplay data will indirectly shape design changes.
   - Academia: Third-year CMGT students and their educators will benefit from improved learning outcomes.
   - Stakeholders at BUas: Results could impact how player analytics are integrated into educational and professional practices.

6. **What are the benifits of the project?**
   - Improves gameplay by using empirical insights.
   - Provides students with advanced tools for game design.
   - Encourages ethical game development.
   - Enhances player engagement and satisfaction.

7. **What are the problems or concerns that might arise in connection with this project**
   - Ensuring data reliability and accuracy for robust analytics.
   - Addressing privacy concerns by anonymizing user data.
   - Managing bias in datasets to ensure fair insights.
   - Handling technical challenges with synchronizing data streams.
   - Preventing misinterpretation of data or findings.

## 1 Algoritms
This part of the DEDA is important for us because this project makes use of LLM's.
1. **Does the project make use of an algorithm, or some form of machine learning or neural networks?**

   Yes, it does. It uses a RoBerta model (for the sentiment analysis)and a CNN model(facial expression model).

   ### Neil - [ Sentiment Analysis model](https://github.com/BredaUniversityADSAI/2024-25ab-fai3-specialisation-project-team-game-design-analytical-toolkit-1/blob/b61cb83b8bb33b7cf85715eeedb73c589b03dae3/Models/Transformers_roBERTa.ipynb)

   ### Neil - [ Facial Expression model](https://github.com/BredaUniversityADSAI/2024-25ab-fai3-specialisation-project-team-game-design-analytical-toolkit-1/blob/b61cb83b8bb33b7cf85715eeedb73c589b03dae3/Models/model_5.ipynb)

2. **Is there someone within the team that can explain how the algorithm in question works?**

   Yes, the group who worked on the Machine Learning models.
    * The group who worked on the models:
        * Neil - Machine Learning models, evaluation of the ML models

3. **Is there someone who can provide an explanation that is accessible to the wider public?**

   Yes, everyone in the team who worked on this project.


## 2 Source
This part of the DEDA is not important because we collected the data making the source of the data reliable.
1. **Where do the datasets come from?**

   From tools like Openface, Tobii eye tracker, OBS, and Empatica sensors.

2. **In what ways have you checked the quality of the data?**

   We have all performed and EDA on the datasets to check how accurate the data is and what sort of things we can get out of the data that would be useful to us for the research.

   ### Nick, Rami, Neil - [Data quality report](https://edubuas-my.sharepoint.com/:w:/g/personal/221270_buas_nl/EQvJgXtYna9Kpu58Bx55OT8BwWWuk7m2_vBHyY8saf1-tg?e=hiVFoY)


3. **Do the data have an expiration date?**

   No, the data does not have an expiration date.

## 3 Anonymization
This part of the DEDA is not important for this project because the data is aldready anonimized as we are doing our project with the user anonymized.

## 4 Visualization
This part of the DEDA is important for this project because we need to visialize the project in a way that be of use to our clients. This way they can use the final product to improve their game.
1. **How will the results of the project be presented? Are the results suitable for visualization?**

   Results will be presented via dashboards and graphs, suitable for easy interpretation.

2. **What alternative of viualizing the result sare there?**

   Interactive visualizations, heatmaps, and real-time data insights.

4. **Are the result suitable for visualisation?**

   Yes, data from multiple streams lends itself well to visualization.

## 5 Access
This part of the DEDA is slightly less important for the project as the product owner and everyone in our team has access to the data on the condition that is not shared with other people outside of this project.
1. **Who has access to the data and under what condition?**

   The product owner and everyone from our team has access to the data under the condition that we will not show/ send the data to anyone that is not part of the project.
2. **How is the access monitored?**

   Access is currently not actively monitored but governed by team trust.

## 6 Sharing, reusing and repurposing
This part of the DEDA is an important part of the project because we need to know the obligations for sharing, reusing the data.
1. **Is any of the data suitable for reuse, and if so under what conditions and what (new) purpose could the be reused.**

   Yes, data could be reused for further academic research with anonymization.

2. **Are there any obligations (not) to make the data publicly available? If you were to provide open access to parts of the data,what opportunities/ risks would arise?**

   Data cannot be made public without explicit permissions, to avoid privacy risks.

## 7 Responsibility
This part of the DEDA is not important for our project as we are all responsible for the project.
1. **Which laws and regulations apply to your project?**

   The GDPR rules apply to this project.

2. **Who is ultimately responsible for the project?**

   The team as a whole is responsible for the project.

3.  **Are the duties and responsibilities of that person clear, with regards to this project?**

   Yes, the duties and responsibilities of the person are clear. There will be some further description of the tasks in the Trello board.

4.  **Is the project suitable for cooperation with (commercial) partners? If so which parties could that be?**

   Yes, the project is suitable for cooperation with game development companies.

## 8 Communication
This part of the DEDA is important for the project because we need to have a proper way to communicate with each-other to make sure we are all on the same page.
1. **What is the communication strategy with regard to this project? Are all parties involved in agreement as to this strategy?**

   We will communicate with each-other by a call/ group chat that we use every day. We meet with the product owners once a week to show the progress that we have made sp far and get their thoughts on the work.

2. **What communication strategies are there for cases in which something goes wrong, and who is responsible for them?**

   We as a team will be held responsible if something goes wrong.

## 9 Transparency
This part of the DEDA is slightly important. Transparency builds trust but isn't citizen-facing.

1. **Does the project risk generating public concern or outrage?**

   No, data is anonymized and ethically sourced.

2. **How transparent are you about this project towards citizens?**

   Project outcomes will primarily benefit the stakeholders.

3. **Do citizens have the opportunity to raise objections to the results of the project?**

   N/A, as data is anonymized and pre-collected.

4. **Can citizens opt out of their involvement in the project? If so, when and how can they do this?**

   N/A, as data is anonymized and pre-collected.

## 10 Privacy
This part of the project is not important as there is not private data.
1. **Is there a data protection officer or data privacy officer involved in this project?**

   No, there is no data protection officer or data privacy officer that is involved in this project.

2. **Have you conducted a PIA (Privacy Impact Assessment) or DPIA (Data Protection Impact Assessment)?**

   No, there is no personal data involved.

3. **Does this project make use of personal data? If not, continue with "Bias."**

   No, there is no personal data involved.

4. **Do the data provide insight into the personal lives of citizens?**

   No, there is no personal data involved.

## 11 Bias
This part of the DEDA framework is important since bias in data has negative consecucenses the biggest being inaccurate predictions or decisions and reduced trust and credibility. We are not including any demographic data besides age and gender (optional), since it focuses on gameplay behavior rather than personal or demographic data.
1. **As a member of the project, what outcomes do you expect?**

    We expect to gain actionable insights into player behavior during gameplay, using biosignals and in-game data to inform game design. The results should improve the user experience and enhance gameplay strategies for players.

    Some biases we can expect are measurement bias and are at risk of observer bias. Measurement bias since we found during testing that the Empatica sensor is not always collecting data and some data streams like the inter beat interval is not collected at all. The observer bias can occure since how a person reacts to something can be heavily influenced by cultural and demographic factors (Scherer, K. R., & Wallbott, H. G., 1994) which we are not collecting. If future users of our toolkit do not account for this are at risk to make wrong inferences about the data.

2. **Is there anything about this project that makes you uneasy? If so, discuss these concerns.**

There are ethical and moral risks associated with the possible use cases for this toolkit. We designed the toolkit to enable game designers and researchers to better understand how players respond to and interact with a game. This allows the toolkit to be used for use cases such as:

- Behavioral design
- Emotional design
- Attention engineering
- Dark patterns

Most of these use cases aren't necessarily bad. However, it is not unheard of for tech companies, content creators, or game developers to make their products deliberately addictive to improve their bottom line for example childrens shows from Cocomelon (Travers, 2024; Psychologs Magazine, 2024; Heaven, 2014). Or games like Candy crush just to knew a few examples (Heaven, 2014).

3. **Will the results of the analysis be evaluated by a human, before being implemented?**

    Yes, all results will be critically reviewed by team members and the product owner to ensure the interpretations align with the project's goals and avoid any erroneous conclusions.

4. **Is there a risk that your project could contribute to discrimination against certain people or groups?**

    No, the project is focused on understanding gameplay behavior and is not linked to demographic or identity-based data. The nature of the data ensures that it remains unbiased towards any specific group.

5. **Are all relevant citizens adequately represented within your data(sets)? Which ones are missing or under-represented?**

    N/A. The dataset is limited to gameplay sessions and biosignal data from participants, with no relation to broader citizen representation. It does not include variables like demographics or socio-economic factors.

6. **Is there a feedback loop in the model that might have negative consequences?**

    There is no feedback loop in this project. The insights derived are static and used to inform game design rather than adaptive or self-perpetuating models that could create negative consequences.

7. **Are you gathering the information that is appropriate for the purposes of your project?**

    Yes, all the data collected (biosignals, gaze, key logging, and gameplay videos) directly aligns with the objectives of analyzing player behavior and improving game design.

8. **Is there a risk that the project will unintentionally create incentives for undesirable behaviour?**

    No, the project is focused on improving gameplay mechanics and player experience. There are no apparent risks of incentivizing undesirable behavior through the insights.

9.  **Function creep: can you imagine a future scenario in which the results of your project could be (mis)used for alternative purposes?**

    Yes, there is a hypothetical risk that biosignal data could be repurposed for intrusive monitoring or behavioral profiling in contexts unrelated to gaming. To mitigate this, we ensure data is anonymized and securely stored.

10. **Do your answers change when you consider possible long-term effects? Why?**

    No significant changes arise. The long-term effects are expected to remain consistent with our intentions, provided the data is handled responsibly and kept within the context of game design research. Misuse risks can be minimized by adhering to strict data privacy protocols.



### References
- Travers, M. (2024, May 17). *Why kids' shows like CoComelon hamper critical brain development*. Forbes. Retrieved from https://www.forbes.com/sites/traversmark/2024/05/17/why-kids-shows-like-cocomelon-hamper-critical-brain-development/
- Psychologs Magazine. (2024). *The CoComelon nightmare: Educational tool or a cause for concern?* Medium. Retrieved from https://medium.com/psychologs-magazine/the-cocomelon-nightmare-educational-tool-or-a-cause-for-concern-01d888797fbd
- Psychologs. (2024). *The CoComelon nightmare: Educational tool or a cause for concern?* Retrieved from https://www.psychologs.com/the-cocomelon-nightmare-educational-tool-or-a-cause-for-concern/
- Heaven, D. (2014). *Engineered compulsion: why Candy Crush is the future of more than games*. New Scientist, 222(2971), 38-41. https://doi.org/10.1016/S0262-4079(14)61069-1
- Scherer, K. R., & Wallbott, H. G. (1994). Evidence for universality and cultural variation of differential emotion response patterning. *Journal of Personality and Social Psychology, 66*(2), 310–328. https://doi.org/10.1037/0022-3514.66.2.310
