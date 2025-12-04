// Initialize the image upload interface and handle UI logic
function init() {
  const inputFile = document.getElementById("inputFile1");
  const uploadBtn = document.getElementById("uploadBtn");
  const pageDiv = document.getElementById("page");
  const loadingScreen = document.getElementById("loading-screen");
  const errorMessage = document.getElementById("error-message");
  const selectImageBtn = document.getElementById("selectImageBtn");

  console.log("Init function loaded");

  // If file input exists, set up change event listener
  if (inputFile) {
    inputFile.addEventListener("change", function (event) {
      const file = event.target.files[0];
      const imageContainer = document.getElementById("image");

      console.log("File selected:", file);

      if (file) {
        // Allowed image types
        const validTypes = ["image/jpeg", "image/png", "image/jpg"];
        console.log("File type:", file.type);

        // If file is not a supported type, show error message and reset UI
        if (!validTypes.includes(file.type)) {
          console.log("Unsupported file format");

          errorMessage.textContent =
            "Unsupported file format. Please upload a JPG or PNG image.";
          errorMessage.classList.remove("invisible");
          uploadBtn.classList.add("invisible");

          imageContainer.innerHTML = "";
          imageContainer.classList.add("invisible");

          selectImageBtn.classList.add("btn--error");
          setTimeout(() => {
            selectImageBtn.classList.remove("btn--error");
          }, 600);
          return;
        }

        // Valid file selected, show preview and enable upload button
        console.log("Valid image selected");
        errorMessage.classList.add("invisible");
        mostrarimage(event);
        uploadBtn.classList.remove("invisible");
      } else {
        // No file selected
        console.log("No file selected");

        uploadBtn.classList.add("invisible");
        errorMessage.textContent = "Please select an image file.";
        errorMessage.classList.remove("invisible");

        imageContainer.innerHTML = "";
        imageContainer.classList.add("invisible");
      }
    });

    // Show loading screen on upload button click
    uploadBtn.addEventListener("click", function () {
      console.log("Upload button clicked");
      pageDiv.classList.add("invisible");
      loadingScreen.classList.remove("invisible");
    });
  }
}

// Function to preview the uploaded image
function mostrarimage(event) {
  const file = event.target.files[0];
  if (!file) return;

  console.log("Displaying image:", file.name);

  const reader = new FileReader();

  reader.onload = function (e) {
    const img = document.createElement("img");
    img.src = e.target.result;
    img.classList.add("image");

    const container = document.getElementById("image");
    container.innerHTML = "";
    container.appendChild(img);
    container.classList.remove("invisible");

    console.log("Image preview updated");
  };

  reader.readAsDataURL(file);
}

// Run init when page loads
window.addEventListener("load", init);

// Fetch and render metrics when the DOM is ready
$(document).ready(function () {
  console.log("Document ready. Fetching metrics...");

  fetch("/metrics_data")
    .then((response) => {
      console.log("Metrics response received");
      return response.json();
    })
    .then((data) => {
      console.log("Metrics data parsed:", data);

      // Render last image detections list
      if ($(".lastImageDetections").length) {
        const lastDetections = data.last_image.detections;
        console.log("Last image detections:", lastDetections);

        $(".lastImageDetections").empty();
        lastDetections.forEach((det) => {
          $(".lastImageDetections").append(
            `<li class="metrics-list-values">${det.class} ${det.score}</li>`
          );
        });
      }

      // Update last image name
      if ($("#lastImageName").length) {
        $("#lastImageName").text(data.last_image.image_name);
      }

      // Update total number of images
      if ($("#totalImages").length) {
        $("#totalImages").text(data.total_images);
      }

      // Update average FPS
      if ($("#avgFps").length) {
        $("#avgFps").text(data.avg_fps);
      }

      // Render bar chart for average confidence per class
      if ($("#avgConfidencePerClass").length && data.avg_confidences_per_class) {
        const detections = data.total_detections_per_class;
        const confidences = data.avg_confidences_per_class;

        const classNames = Object.keys(detections);
        const avgScores = classNames.map((cls) => confidences[cls]);

        Plotly.newPlot(
          "avgConfidencePerClass",
          [
            {
              x: classNames,
              y: avgScores,
              type: "bar",
              marker: { color: "darkorange" },
            },
          ],
          {
            title: "Average Confidence per Class",
            xaxis: { title: "Class" },
            yaxis: { title: "Confidence Score" },
          }
        );
        console.log("Confidence plot rendered");
      }

      // Render total detections per class summary blocks
      if ($("#Detected_Images").length) {
        const classNames = Object.keys(data.total_detections_per_class);
        const counts = Object.values(data.total_detections_per_class);
        const container = $("#Detected_Images");
        container.empty();

        for (let i = 0; i < classNames.length; i++) {
          const cls = classNames[i];
          const count = counts[i];

          const metricDiv = $("<div>").addClass("metrics-summary");
          const title = $("<h3>").text(cls);
          const h1 = $("<h1>").addClass("metric-value");
          const span = $("<span>").text(count);

          h1.append(span);
          metricDiv.append(title).append(h1);
          container.append(metricDiv);
        }

        console.log("Metrics UI updated");
      }
    })
    .catch((err) => {
      console.error("Error fetching metrics data:", err);
    });
});
