<?php
/**
 * Question Funnel - send Elementor "Free chapter" sign-ups to HubSpot (free CRM).
 *
 * Where it lives: WordPress > Snippets (Code Snippets plugin), "Run snippet everywhere".
 * Could equally be dropped into wp-content/mu-plugins/ as a one-file plugin.
 *
 * How it works:
 *   - Elementor Pro fires `elementor_pro/forms/new_record` after a form passes validation.
 *   - For our popup form only (Form Name "signup_free_chapter"), we POST first name, email and the
 *     visitor's GA4 client id to HubSpot's Forms API (no API key needed: portal id + form id only).
 *   - HubSpot creates (or updates) the contact and records a form submission on it.
 *   - Elementor still saves its own copy under Elementor > Submissions as a backup.
 *
 * HubSpot side:
 *   - Account (portal) 248249221
 *   - Form "Landing page - Free chapter sign-up (Elementor)" 2d5b1ffd-7dc7-4ecd-b5b1-7e2e727e7b47
 *     (fields: firstname, email, ga4_client_id; "Create new contacts for email addresses" = On)
 *   - Custom contact property "GA4 Client ID" (ga4_client_id)
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action( 'elementor_pro/forms/new_record', function ( $record, $handler ) {
	$portal_id   = '248249221';
	$form_guid   = '2d5b1ffd-7dc7-4ecd-b5b1-7e2e727e7b47';
	$target_form = 'signup_free_chapter';

	if ( $record->get_form_settings( 'form_name' ) !== $target_form ) {
		return;
	}

	$raw    = (array) $record->get( 'fields' );
	$value  = function ( $id ) use ( $raw ) {
		return isset( $raw[ $id ]['value'] ) ? trim( (string) $raw[ $id ]['value'] ) : '';
	};
	$email  = sanitize_email( $value( 'email' ) );
	if ( ! is_email( $email ) ) {
		return; // Elementor already validates; nothing to send without an email.
	}

	// Elementor field id => HubSpot contact property.
	$fields = array(
		array( 'objectTypeId' => '0-1', 'name' => 'email', 'value' => $email ),
		array( 'objectTypeId' => '0-1', 'name' => 'firstname', 'value' => sanitize_text_field( $value( 'first_name' ) ) ),
	);
	$ga_client_id = $value( 'ga_client_id' );
	if ( preg_match( '/^\d+\.\d+$/', $ga_client_id ) ) {
		$fields[] = array( 'objectTypeId' => '0-1', 'name' => 'ga4_client_id', 'value' => $ga_client_id );
	}

	// Page the visitor signed up on (Elementor posts the page URL as "referrer").
	$page_uri = isset( $_POST['referrer'] ) ? esc_url_raw( wp_unslash( $_POST['referrer'] ) ) : home_url( '/' );
	$context  = array(
		'pageUri'  => $page_uri,
		'pageName' => 'The Question Funnel - landing page (free chapter popup)',
	);
	if ( ! empty( $_SERVER['REMOTE_ADDR'] ) && filter_var( wp_unslash( $_SERVER['REMOTE_ADDR'] ), FILTER_VALIDATE_IP ) ) {
		$context['ipAddress'] = sanitize_text_field( wp_unslash( $_SERVER['REMOTE_ADDR'] ) );
	}
	if ( ! empty( $_COOKIE['hubspotutk'] ) ) {
		$context['hutk'] = sanitize_text_field( wp_unslash( $_COOKIE['hubspotutk'] ) );
	}

	$response = wp_remote_post(
		"https://api.hsforms.com/submissions/v3/integration/submit/{$portal_id}/{$form_guid}",
		array(
			'timeout' => 10,
			'headers' => array( 'Content-Type' => 'application/json' ),
			'body'    => wp_json_encode( array( 'fields' => $fields, 'context' => $context ) ),
		)
	);

	$code = is_wp_error( $response ) ? 0 : (int) wp_remote_retrieve_response_code( $response );
	if ( $code < 200 || $code >= 300 ) {
		$detail = is_wp_error( $response ) ? $response->get_error_message() : wp_remote_retrieve_body( $response );
		error_log( '[Question Funnel] HubSpot submission failed (' . $code . '): ' . $detail );
		// Visible to logged-in admins only; visitors still see the normal success message.
		$handler->add_admin_error_message( 'HubSpot sync failed (' . $code . '): ' . substr( (string) $detail, 0, 300 ) );
	}
}, 10, 2 );
