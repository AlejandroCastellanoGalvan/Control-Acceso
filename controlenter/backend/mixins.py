from django.db.models import Q
from urllib.parse import urlencode

class SearchMixin:
    search_field = 'search'
    search_fields = []

    def get_queryset(self):
        queryset = super().get_queryset()

        # Filtrar por búsqueda si se ha proporcionado
        search_query = self.request.GET.get(self.search_field)
        if search_query:
            query = Q()
            for field in self.search_fields:
                query |= Q(**{f'{field}__icontains': search_query})
            queryset = queryset.filter(query)

        return queryset
    

class ComunidadFiltroMixin:
    filtro_params_keys = ['comunidad', 'search']  # Añade aquí los filtros globales que uses

    def get_filtro_params(self):
        request_data = self.request.GET if self.request.method == 'GET' else self.request.POST
        return {
            key: request_data.get(key)
            for key in self.filtro_params_keys
            if request_data.get(key)
        }

    def get_success_url(self):
        base_url = super().get_success_url() if hasattr(super(), 'get_success_url') else self.success_url
        params = self.get_filtro_params()
        if params:
            return f"{base_url}?{urlencode(params)}"
        return base_url

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['back_params'] = self.get_filtro_params()
        return context