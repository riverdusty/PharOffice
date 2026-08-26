Class {
	#name : 'BaselineOfPharOffice',
	#superclass : 'BaselineOf',
	#category : 'BaselineOfPharOffice',
	#package : 'BaselineOfPharOffice'
}

{ #category : 'as yet unclassified' }
BaselineOfPharOffice >> baseline: spec [

	<baseline>
	spec for: #common do: [
			spec baseline: 'Soil' with: [ spec repository: 'github://riverdusty/Soil:fix-1005-windows-writes/src' ].
			spec baseline: 'XMLParserHTML' with: [ spec repository: 'github://pharo-contributions/XML-XMLParserHTML/src' ].
			spec baseline: 'PharoOpenDocument' with: [ spec repository: 'github://riverdusty/Pharo-OpenDocument:main/src' ].
			spec package: 'PharOffice-Core'.
			spec package: 'PharOffice-Storage' with: [ spec requires: #( 'Soil' ) ].
			spec package: 'PharOffice-Web' with: [ spec requires: #( 'XMLParserHTML' ) ].
			spec package: 'PharOffice-Mail-Model' with: [ spec requires: #( 'PharOffice-Storage' ) ].
			spec package: 'PharOffice-Mail-UI' with: [ spec requires: #( 'PharOffice-Core' 'PharOffice-Mail-Model' 'PharOffice-Web' ) ].
			spec package: 'PharOffice-Mail-Tests' with: [ spec requires: #( 'PharOffice-Mail-Model' ) ].
			spec package: 'PharOffice-Writer-Model' with: [ spec requires: #( 'PharOffice-Storage' 'PharoOpenDocument' ) ].
			spec package: 'PharOffice-Writer-UI' with: [ spec requires: #( 'PharOffice-Core' 'PharOffice-Writer-Model' ) ].
			spec package: 'PharOffice-Writer-Tests' with: [ spec requires: #( 'PharOffice-Writer-Model' ) ].
			spec package: 'PharOffice-Core-Tests' with: [ spec requires: #( 'PharOffice-Core' 'PharOffice-Mail-UI' ) ].
			spec package: 'PharOffice-Storage-Tests' with: [ spec requires: #( 'PharOffice-Storage' 'PharOffice-Mail-Model' ) ].
			spec package: 'PharOffice-Web-Tests' with: [ spec requires: #( 'PharOffice-Web' ) ].
			spec group: 'Core' with: #( 'PharOffice-Core' 'PharOffice-Storage' ).
			spec group: 'Web' with: #( 'PharOffice-Web' ).
			spec
				group: 'Mail'
				with: #( 'PharOffice-Core' 'PharOffice-Storage' 'PharOffice-Web' 'PharOffice-Mail-Model' 'PharOffice-Mail-UI' ).
			spec group: 'Writer' with: #( 'PharOffice-Core' 'PharOffice-Storage' 'PharOffice-Writer-Model' 'PharOffice-Writer-UI' ).
			spec
				group: 'Tests'
				with:
				#( 'PharOffice-Core-Tests' 'PharOffice-Storage-Tests' 'PharOffice-Web-Tests' 'PharOffice-Mail-Tests' 'PharOffice-Writer-Tests' ).
			spec group: 'default' with: #( 'Mail' 'Writer' 'Tests' ) ]
]
