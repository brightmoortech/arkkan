CREATE FUNCTION arkkan_api.list_resource_types()
RETURNS jsonb LANGUAGE plpgsql STABLE SECURITY DEFINER
SET search_path = pg_catalog
AS $body$
DECLARE
    payload jsonb;
BEGIN
    SELECT COALESCE(pg_catalog.jsonb_agg(pg_catalog.jsonb_build_object(
        'slug', t.slug, 'description', t.description, 'is_system', t.is_system)
        ORDER BY t.slug), '[]'::jsonb)
    INTO payload FROM arkkan.resource_types AS t;
    RETURN arkkan.api_response('list_resource_types', 'success', payload, NULL);
END;
$body$;
REVOKE ALL ON FUNCTION arkkan_api.list_resource_types() FROM PUBLIC;
