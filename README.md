# Automated Asset Generation and Rendering Pipelines

A collection of tools for automated asset generation, rendering, image processing, and e-commerce integration.

The repository is organized around two rendering pipelines used for automated asset production.

## Product Owner Demonstration Video

<p align="center">
  <a href="https://www.youtube.com/watch?v=UxN6RDeJd9c">
    <img
      src="https://img.youtube.com/vi/UxN6RDeJd9c/maxresdefault.jpg"
      width="65%"
      alt="Production Pipeline Demonstration"
    />
  </a>
</p>

## 2D Asset Pipeline

Generate final assets from layered PSD templates and artwork files.

<p align="center">
  <img src="twodrender.png" width="65%">
  <br>
  <em>2D Pipeline</em>
</p>

### Components

#### psd_extractor.py

* PSD layer extraction
* Layer hierarchy traversal
* Mask extraction
* Blend mode extraction

#### img_composer.py

* Layer composition
* Artwork replacement
* Mask application
* Blend processing
* Final image generation

---

## 3D Asset Pipeline

Generate rendered product images and interactive web previews from artwork and FBX models.

<p align="center">
  <img src="blenderrender.png" width="65%">
  <br>
  <em>Blender Rendering Pipeline</em>
</p>

<p align="center">
  <img src="threejsrender.png" width="65%">
  <br>
  <em>THREE.js Rendering Pipeline</em>
</p>


### Components

#### 3d_render.py

* Render configuration
* Scene generation
* Asset preparation
* Texture assignment
* Blender automation

#### img_gen.py

* Blender scene creation
* FBX loading
* Material setup
* Camera configuration
* Lighting configuration
* Batch rendering

#### 3d_web_render.js

* Three.js visualization
* FBX loading
* Dynamic texture replacement
* Interactive camera movement
* Real-time rendering

---

## Supporting Systems

### Image Processing

* RGB/CMYK conversion
* Image resizing
* Texture preparation

### E-Commerce Integrations

* WooCommerce product management
* Product variation generation
* Media synchronization

### Affiliate Management

* AffiliateWP integration
* Affiliate provisioning workflows

### Cloud Storage

* Google Drive uploads
* Automated asset distribution

---

## Technologies

* Python
* Django
* Blender Python API
* Three.js
* OpenCV
* Pillow (PIL)
* Wand
* PSD Tools
* WooCommerce REST API
* AffiliateWP API
* Google Drive API

---

## Disclaimer

This repository contains sanitized examples derived from production systems.

Business-specific models, credentials, customer information, proprietary templates, and business rules were intentionally removed or generalized while preserving the technical architecture and implementation.

The publication of the source code included in this repository was authorized by the intellectual property holders of the original systems.