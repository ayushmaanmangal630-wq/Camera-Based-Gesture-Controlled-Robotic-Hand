#include <WiFi.h>

#include <WebServer.h>

#include <ESP32Servo.h>



const char\* WIFI_SSID = "Prosthetic_Arm";

const char\* WIFI_PASSWORD = "12345678";



WebServer server(80);





// =====================================================

// SERVO OBJECTS

// =====================================================



Servo thumbServo;

Servo indexServo;

Servo middleServo;

Servo ringServo;

Servo littleServo;





// =====================================================

// GPIO PINS

// DO NOT CHANGE

// =====================================================



#define THUMB_PIN   22

#define INDEX_PIN   18

#define MIDDLE_PIN  21

#define RING_PIN    23

#define LITTLE_PIN  19





// =====================================================

// SERVO CALIBRATION

// =====================================================



// ---------------- THUMB ----------------



const int THUMB_MIN    = 0;

const int THUMB_MAX    = 180;

const int THUMB_START  = 90;

const int THUMB_CENTER = 90;





// ---------------- INDEX ----------------

// WEBPAGE RANGE = 0 to 180

// INTERNAL SERVO SIGNAL IS REVERSED

//

// Slider 0   -> Servo 180

// Slider 180 -> Servo 0



const int INDEX_MIN    = 0;

const int INDEX_MAX    = 180;

const int INDEX_START  = 90;

const int INDEX_CENTER = 90;





// ---------------- MIDDLE ----------------



const int MIDDLE_MIN    = 0;

const int MIDDLE_MAX    = 180;

const int MIDDLE_START  = 90;

const int MIDDLE_CENTER = 90;





// ---------------- RING ----------------



const int RING_MIN    = 0;
const int RING_MAX    = 180;
const int RING_START  = 90;
const int RING_CENTER = 90;





// ---------------- LITTLE / PINKY ----------------



const int LITTLE_MIN    = 0;

const int LITTLE_MAX    = 75;

const int LITTLE_START  = 35;

const int LITTLE_CENTER = 35;





// =====================================================

// CURRENT ANGLES

// These store the WEBPAGE angles

// =====================================================



int thumbAngle  = THUMB_START;

int indexAngle  = INDEX_START;

int middleAngle = MIDDLE_START;

int ringAngle   = RING_START;

int littleAngle = LITTLE_START;





// =====================================================

// SET ALL SERVOS

// =====================================================



void setServos(

  int thumb,

  int index,

  int middle,

  int ring,

  int little

)

{

  // Limit values



  thumb = constrain(

    thumb,

    THUMB_MIN,

    THUMB_MAX

  );



  index = constrain(

    index,

    INDEX_MIN,

    INDEX_MAX

  );



  middle = constrain(

    middle,

    MIDDLE_MIN,

    MIDDLE_MAX

  );



  ring = constrain(

    ring,

    RING_MIN,

    RING_MAX

  );



  little = constrain(

    little,

    LITTLE_MIN,

    LITTLE_MAX

  );





  // Store webpage angles



  thumbAngle  = thumb;

  indexAngle  = index;

  middleAngle = middle;

  ringAngle   = ring;

  littleAngle = little;





  // ---------------------------------------------------

  // THUMB

  // ---------------------------------------------------



  thumbServo.write(thumbAngle);





  // ---------------------------------------------------

  // INDEX

  // REVERSED

  // ---------------------------------------------------



  int indexServoAngle = INDEX_MAX - indexAngle;



  indexServoAngle = constrain(

    indexServoAngle,

    INDEX_MIN,

    INDEX_MAX

  );



  indexServo.write(indexServoAngle);





  // ---------------------------------------------------

  // MIDDLE

  // ---------------------------------------------------



  middleServo.write(middleAngle);





  // ---------------------------------------------------

  // RING

  // ---------------------------------------------------



  int ringServoAngle = RING_MAX - ringAngle;

  ringServoAngle = constrain(
    ringServoAngle,
    RING_MIN,
    RING_MAX
  );

  ringServo.write(ringServoAngle);





  // ---------------------------------------------------

  // LITTLE

  // ---------------------------------------------------



  littleServo.write(littleAngle);





  // Serial monitor



  Serial.print("Thumb=");

  Serial.print(thumbAngle);



  Serial.print(" | Index Web=");

  Serial.print(indexAngle);



  Serial.print(" Servo=");

  Serial.print(indexServoAngle);



  Serial.print(" | Middle=");

  Serial.print(middleAngle);



  Serial.print(" | Ring=");

  Serial.print(ringAngle);



  Serial.print(" | Little=");

  Serial.println(littleAngle);

}





// =====================================================

// HANDLE SERVO CONTROL

// =====================================================



void handleSet()

{

  // ---------------------------------------------------

  // THUMB

  // ---------------------------------------------------



  if (server.hasArg("t"))

  {

    thumbAngle = constrain(

      server.arg("t").toInt(),

      THUMB_MIN,

      THUMB_MAX

    );



    thumbServo.write(thumbAngle);

  }





  // ---------------------------------------------------

  // INDEX

  // REVERSED

  // ---------------------------------------------------



  if (server.hasArg("i"))

  {

    indexAngle = constrain(

      server.arg("i").toInt(),

      INDEX_MIN,

      INDEX_MAX

    );



    int indexServoAngle =

      INDEX_MAX - indexAngle;



    indexServoAngle = constrain(

      indexServoAngle,

      INDEX_MIN,

      INDEX_MAX

    );



    indexServo.write(indexServoAngle);

  }





  // ---------------------------------------------------

  // MIDDLE

  // ---------------------------------------------------



  if (server.hasArg("m"))

  {

    middleAngle = constrain(

      server.arg("m").toInt(),

      MIDDLE_MIN,

      MIDDLE_MAX

    );



    middleServo.write(middleAngle);

  }





  // ---------------------------------------------------

  // RING

  // ---------------------------------------------------



  if (server.hasArg("r"))

  {

    ringAngle = constrain(

      server.arg("r").toInt(),

      RING_MIN,

      RING_MAX

    );



    int ringServoAngle = RING_MAX - ringAngle;

    ringServoAngle = constrain(
      ringServoAngle,
      RING_MIN,
      RING_MAX
    );

    ringServo.write(ringServoAngle);

  }





  // ---------------------------------------------------

  // LITTLE / PINKY

  // ---------------------------------------------------



  if (server.hasArg("p"))

  {

    littleAngle = constrain(

      server.arg("p").toInt(),

      LITTLE_MIN,

      LITTLE_MAX

    );



    littleServo.write(littleAngle);

  }





  // Very small response



  server.send(

    200,

    "text/plain",

    "OK"

  );

}





// =====================================================

// WEBPAGE

// =====================================================



void handleRoot()

{

  String html = R"rawliteral(



<!DOCTYPE html>



<html>



<head>



<meta name="viewport"

content="width=device-width, initial-scale=1">



<title>ESP32 Prosthetic Arm</title>



<style>



body {

  font-family: Arial, sans-serif;

  background: #111827;

  color: white;

  margin: 0;

  padding: 20px;

}



.container {

  max-width: 700px;

  margin: auto;

}



h1 {

  text-align: center;

  margin-bottom: 30px;

}



.card {

  background: #1f2937;

  padding: 20px;

  margin-bottom: 15px;

  border-radius: 15px;

}



.name {

  font-size: 20px;

  font-weight: bold;

  margin-bottom: 10px;

}



.value {

  font-size: 20px;

  text-align: right;

  margin-bottom: 10px;

}



input[type=range] {

  width: 100%;

  height: 25px;

}



button {

  width: 100%;

  padding: 15px;

  margin-top: 10px;

  border: none;

  border-radius: 10px;

  font-size: 18px;

  font-weight: bold;

  cursor: pointer;

}



.reset {

  background: #2563eb;

  color: white;

}



.zero {

  background: #dc2626;

  color: white;

}



.center {

  background: #059669;

  color: white;

}



.status {

  text-align: center;

  margin-top: 20px;

  color: #9ca3af;

}



</style>



</head>





<body>



<div class="container">



<h1>🤖 Prosthetic Arm Control</h1>





<!-- =================================================

     THUMB

\================================================== -->



<div class="card">



<div class="name">

Thumb

</div>



<div class="value">

<span id="thumbValue">90</span>°

</div>



<input

type="range"

min="0"

max="180"

step="1"

value="90"

id="thumb"

oninput="updateServo('t', this.value, 'thumbValue')"

>



</div>





<!-- =================================================

     INDEX

\================================================== -->



<div class="card">



<div class="name">

Index Finger

</div>



<div class="value">

<span id="indexValue">90</span>°

</div>



<input

type="range"

min="0"

max="180"

step="1"

value="90"

id="index"

oninput="updateServo('i', this.value, 'indexValue')"

>



</div>





<!-- =================================================

     MIDDLE

\================================================== -->



<div class="card">



<div class="name">

Middle Finger

</div>



<div class="value">

<span id="middleValue">90</span>°

</div>



<input

type="range"

min="0"

max="180"

step="1"

value="90"

id="middle"

oninput="updateServo('m', this.value, 'middleValue')"

>



</div>





<!-- =================================================

     RING

\================================================== -->



<div class="card">



<div class="name">

Ring Finger

</div>



<div class="value">

<span id="ringValue">90</span>°

</div>



<input

type="range"

min="0"

max="180"

step="1"

value="90"

id="ring"

oninput="updateServo('r', this.value, 'ringValue')"

>



</div>





<!-- =================================================

     LITTLE

\================================================== -->



<div class="card">



<div class="name">

Little Finger

</div>



<div class="value">

<span id="littleValue">35</span>°

</div>



<input

type="range"

min="0"

max="75"

step="1"

value="35"

id="little"

oninput="updateServo('p', this.value, 'littleValue')"

>



</div>





<!-- =================================================

     BUTTONS

\================================================== -->



<button

class="center"

onclick="centerAll()">



CENTER ALL



</button>





<button

class="zero"

onclick="zeroAll()">



SET ALL — 0°



</button>





<button

class="reset"

onclick="resetAll()">



RESET TO START POSITION



</button>





<div

class="status"

id="status">



ESP32 Connected



</div>



</div>





<script>



// =====================================================

// LOW-LAG SERVO COMMUNICATION

// =====================================================



// Keeps only the newest request.

// Older slider requests are cancelled.



let activeRequest = null;





// =====================================================

// UPDATE SERVO

// =====================================================



function updateServo(parameter, value, displayID)

{

  document.getElementById(displayID).innerText = value;





  // Cancel previous request



  if (activeRequest !== null)

  {

    activeRequest.abort();

  }





  // Create new request



  activeRequest = new AbortController();





  fetch(

    "/set?" + parameter + "=" + value,

    {

      signal: activeRequest.signal,

      cache: "no-store"

    }

  )



  .then(function(response)

  {

    document.getElementById("status").innerText =

      "Connected";

  })



  .catch(function(error)

  {

    // Ignore cancelled requests



    if (error.name !== "AbortError")

    {

      document.getElementById("status").innerText =

        "Connection error";

    }

  });

}





// =====================================================

// CENTER ALL

// =====================================================



function centerAll()

{

  let thumb  = 90;

  let index  = 90;

  let middle = 90;

  let ring   = 90;

  let little = 40;





  document.getElementById("thumb").value = thumb;

  document.getElementById("index").value = index;

  document.getElementById("middle").value = middle;

  document.getElementById("ring").value = ring;

  document.getElementById("little").value = little;





  document.getElementById("thumbValue").innerText = thumb;

  document.getElementById("indexValue").innerText = index;

  document.getElementById("middleValue").innerText = middle;

  document.getElementById("ringValue").innerText = ring;

  document.getElementById("littleValue").innerText = little;





  fetch(

    "/set?t=" + thumb +

    "&i=" + index +

    "&m=" + middle +

    "&r=" + ring +

    "&p=" + little,

    {

      cache: "no-store"

    }

  );





  document.getElementById("status").innerText =

    "All servos centered";

}





// =====================================================

// ZERO ALL

// =====================================================



function zeroAll()

{

  document.getElementById("thumb").value = 0;

  document.getElementById("index").value = 0;

  document.getElementById("middle").value = 0;

  document.getElementById("ring").value = 0;

  document.getElementById("little").value = 0;





  document.getElementById("thumbValue").innerText = 0;

  document.getElementById("indexValue").innerText = 0;

  document.getElementById("middleValue").innerText = 0;

  document.getElementById("ringValue").innerText = 0;

  document.getElementById("littleValue").innerText = 0;





  fetch(

    "/set?t=0&i=0&m=0&r=0&p=0",

    {

      cache: "no-store"

    }

  );





  document.getElementById("status").innerText =

    "All servos set to 0°";

}





// =====================================================

// RESET

// =====================================================



function resetAll()

{

  let thumb  = 90;

  let index  = 90;

  let middle = 90;

  let ring   = 90;

  let little = 40;





  document.getElementById("thumb").value = thumb;

  document.getElementById("index").value = index;

  document.getElementById("middle").value = middle;

  document.getElementById("ring").value = ring;

  document.getElementById("little").value = little;





  document.getElementById("thumbValue").innerText = thumb;

  document.getElementById("indexValue").innerText = index;

  document.getElementById("middleValue").innerText = middle;

  document.getElementById("ringValue").innerText = ring;

  document.getElementById("littleValue").innerText = little;





  fetch(

    "/set?t=" + thumb +

    "&i=" + index +

    "&m=" + middle +

    "&r=" + ring +

    "&p=" + little,

    {

      cache: "no-store"

    }

  );





  document.getElementById("status").innerText =

    "All servos reset";

}



</script>



</body>



</html>



)rawliteral";





  server.send(

    200,

    "text/html",

    html

  );

}





// =====================================================

// SETUP

// =====================================================



void setup()

{

  Serial.begin(115200);



  delay(1000);





  Serial.println();

  Serial.println("==============================");

  Serial.println("PROSTHETIC ARM - ESP32");

  Serial.println("==============================");





  // ===================================================

  // ATTACH SERVOS

  // ===================================================



  thumbServo.attach(THUMB_PIN);

  indexServo.attach(INDEX_PIN);

  middleServo.attach(MIDDLE_PIN);

  ringServo.attach(RING_PIN);

  littleServo.attach(LITTLE_PIN);





  // ===================================================

  // START POSITIONS

  // ===================================================



  setServos(

    THUMB_START,

    INDEX_START,

    MIDDLE_START,

    RING_START,

    LITTLE_START

  );





  // ===================================================

  // WIFI ACCESS POINT

  // ===================================================



  WiFi.mode(WIFI_AP);



  bool apStarted = WiFi.softAP(

    WIFI_SSID,

    WIFI_PASSWORD

  );





  if (apStarted)

  {

    Serial.println("WiFi AP started!");

  }

  else

  {

    Serial.println("WiFi AP FAILED!");

  }





  Serial.println();



  Serial.print("WiFi Name: ");

  Serial.println(WIFI_SSID);



  Serial.print("Password: ");

  Serial.println(WIFI_PASSWORD);



  Serial.print("ESP32 IP: ");

  Serial.println(WiFi.softAPIP());





  // ===================================================

  // WEB SERVER

  // ===================================================



  server.on(

    "/",

    HTTP_GET,

    handleRoot

  );



  server.on(

    "/set",

    HTTP_GET,

    handleSet

  );



  server.begin();





  Serial.println();

  Serial.println("Web server started");

  Serial.println("==============================");

}





// =====================================================

// LOOP

// =====================================================



void loop()

{

  server.handleClient();

}