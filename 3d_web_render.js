function addTexture(model, texture) {

	var texture_reference = new THREE.TextureLoader().load(texture, function (){
		$('body').removeClass('loading')
    });

	model.traverse( function ( child ) {

		if ( child instanceof THREE.Mesh ) {
			child.castShadow = true;
			child.receiveShadow = true;
			if (["material_a", "artwork", "bag_artwork", "paint"].includes(child.material.name)){
	                child.material.map = texture_reference;
	                child.material.needsUpdate = true
			}
		}
	} );
}

function addFloor(scene){

	var planeGeometry = new THREE.PlaneBufferGeometry( 25, 25, 1, 1 );
	var planeMaterial = new THREE.MeshPhongMaterial( {color: 0xffffff, side: THREE.DoubleSide} );
	var plane = new THREE.Mesh( planeGeometry, planeMaterial );
	scene.add( plane );

	planeGeometry.rotateX( 90 * 3.1415/180);
	plane.receiveShadow = true;

}


function addObject(scene, object, texture) {

	const object_loader = new THREE.FBXLoader();
	object_loader.load(object, function ( model ) {
		window.object = model;
		scene.add( model );
		model.scale.set(0.01, 0.01, 0.01);
		model.castShadow = true;
		model.receiveShadow = true;
		addTexture(model, texture);
	 });

}

function addLight(scene) {
	var spotLight = new THREE.SpotLight( 0xffffff, 1, 10, 1, 1, 3 );

	spotLight.position.set(0.5,4,0);
	spotLight.target.position.set(0,0,0);

	spotLight.castShadow = true;
	spotLight.shadow.mapSize.width = 1024;
  	spotLight.shadow.mapSize.height = 1024;
  	spotLight.shadow.camera.fov = 50;

	scene.add( spotLight );
	scene.add( spotLight.target );

	scene.add( new THREE.AmbientLight( 0xffffff , 0.97) );
}


function Render(width, height, object, texture){

	var clock = new THREE.Clock();

    //configura a cena e a camera
	var scene = new THREE.Scene();
	scene.background = new THREE.Color( 0xffffff );

	var camera = new THREE.PerspectiveCamera( 60, width / height, 1, 100 );
	camera.up.set(0, 1, 0);

	//configura o canvas e renderização
	var renderer = new THREE.WebGLRenderer({ antialias: true });
	renderer.domElement.id = 'renderization';
	renderer.setSize( width, height );
	document.getElementById('canvas-holder').appendChild( renderer.domElement );

	renderer.shadowMap.enabled = true;
	renderer.shadowMap.type = THREE.PCFSoftShadowMap;


	addFloor(scene);
	addObject(scene, object, texture);
	addLight(scene);
	
    function render() {

		const time = clock.getElapsedTime()/4;

    	window.requestAnimationFrame( render );

    	camera.position.set(4.5*Math.sin( time ),2,4.5*Math.cos( time ));
    	camera.lookAt(0,0.5,0);

		renderer.render( scene, camera );
    }


    render()

}