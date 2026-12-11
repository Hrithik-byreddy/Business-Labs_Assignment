const express = require("express");
const path = require("path");

const app = express();
app.use(express.static(path.join(__dirname)));

const port = Number(process.env.PORT || 3000);
app.listen(port, () => console.log(`AI Tech Consultant UI running at http://127.0.0.1:${port}`));
