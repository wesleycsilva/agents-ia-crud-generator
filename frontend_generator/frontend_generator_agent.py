"""
Agente responsável pela geração de código frontend em Vue.js 3 com Vuetify.
Cria páginas de listagem, formulários e componentes reutilizáveis.
"""

import os
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from shared.base_agent import BaseAgent
from shared.models import (
    TableMetadata, TableField, DataType, CRUDConfiguration, 
    GenerationResult, ProjectStructure
)


class FrontendGeneratorAgent(BaseAgent):
    """
    Agente especializado na geração de código frontend Vue.js 3/Vuetify.
    Cria interfaces modernas e responsivas para CRUD completo.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("FrontendGenerator", config)
        self.templates_path = Path("frontend_templates")
        self.output_path = Path("generated_frontend")
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa a geração do código frontend.
        
        Args:
            input_data: Deve conter 'table_metadata' (TableMetadata) e 'config' (CRUDConfiguration)
            
        Returns:
            Dicionário com resultado da geração e arquivos criados
        """
        try:
            self.set_status("generating")
            
            if not self.validate_input(input_data):
                raise ValueError("Dados de entrada inválidos")
            
            table_metadata = input_data['table_metadata']
            crud_config = input_data.get('config', CRUDConfiguration(table_metadata))
            
            # Criar estrutura do projeto
            project_structure = await self._create_project_structure(table_metadata, crud_config)
            
            # Gerar arquivos
            generated_files = await self._generate_files(project_structure, table_metadata, crud_config)
            
            self.set_status("completed")
            
            return {
                "success": True,
                "generated_files": generated_files,
                "project_structure": project_structure,
                "message": f"Frontend gerado com sucesso para a tabela '{table_metadata.name}'"
            }
            
        except Exception as e:
            self.log_error(f"Erro durante geração do frontend", e)
            self.set_status("error")
            return {
                "success": False,
                "error": str(e),
                "message": "Falha na geração do frontend"
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Valida os dados de entrada para geração."""
        required_fields = ['table_metadata']
        
        for field in required_fields:
            if field not in input_data:
                self.log_error(f"Campo obrigatório '{field}' não encontrado")
                return False
        
        return True
    
    async def _create_project_structure(self, table_metadata: TableMetadata, 
                                      crud_config: CRUDConfiguration) -> ProjectStructure:
        """Cria a estrutura base do projeto frontend."""
        project_name = f"{table_metadata.name.title()}Frontend"
        
        structure = ProjectStructure(
            project_type="frontend",
            project_name=project_name,
            base_path=str(self.output_path / project_name),
            dependencies=[
                "vue@^3.3.0",
                "vuetify@^3.4.0",
                "@mdi/font@^7.3.0",
                "axios@^1.5.0",
                "vue-router@^4.2.0",
                "pinia@^2.1.0"
            ]
        )
        
        return structure
    
    async def _generate_files(self, project_structure: ProjectStructure, 
                            table_metadata: TableMetadata, 
                            crud_config: CRUDConfiguration) -> List[str]:
        """Gera todos os arquivos necessários para o frontend."""
        generated_files = []
        
        # Criar diretório do projeto
        project_path = Path(project_structure.base_path)
        project_path.mkdir(parents=True, exist_ok=True)
        
        # Gerar arquivos de configuração
        generated_files.extend(await self._generate_config_files(project_path, project_structure))
        
        # Gerar componentes
        generated_files.extend(await self._generate_components(project_path, table_metadata, crud_config))
        
        # Gerar páginas
        generated_files.extend(await self._generate_pages(project_path, table_metadata, crud_config))
        
        # Gerar stores (Pinia)
        generated_files.extend(await self._generate_stores(project_path, table_metadata))
        
        # Gerar serviços
        generated_files.extend(await self._generate_services(project_path, table_metadata))
        
        # Gerar router
        generated_files.append(await self._generate_router(project_path, table_metadata))
        
        # Gerar App.vue
        generated_files.append(await self._generate_app(project_path, table_metadata))
        
        # Gerar main.js
        generated_files.append(await self._generate_main(project_path, project_structure))
        
        return generated_files
    
    async def _generate_config_files(self, project_path: Path, 
                                   project_structure: ProjectStructure) -> List[str]:
        """Gera arquivos de configuração do projeto."""
        generated_files = []
        
        # package.json
        package_json_content = self._generate_package_json(project_structure)
        package_json_path = project_path / "package.json"
        package_json_path.write_text(json.dumps(package_json_content, indent=2), encoding='utf-8')
        generated_files.append(str(package_json_path))
        
        # vite.config.js
        vite_config_content = self._generate_vite_config()
        vite_config_path = project_path / "vite.config.js"
        vite_config_path.write_text(vite_config_content, encoding='utf-8')
        generated_files.append(str(vite_config_path))
        
        # index.html
        index_html_content = self._generate_index_html(project_structure)
        index_html_path = project_path / "index.html"
        index_html_path.write_text(index_html_content, encoding='utf-8')
        generated_files.append(str(index_html_path))
        
        return generated_files
    
    def _generate_package_json(self, project_structure: ProjectStructure) -> Dict[str, Any]:
        """Gera conteúdo do package.json."""
        return {
            "name": project_structure.project_name.lower(),
            "version": "1.0.0",
            "type": "module",
            "scripts": {
                "dev": "vite",
                "build": "vite build",
                "preview": "vite preview"
            },
            "dependencies": {
                dep.split("@")[0]: dep.split("@")[1] if "@" in dep else "latest"
                for dep in project_structure.dependencies
            },
            "devDependencies": {
                "@vitejs/plugin-vue": "^4.4.0",
                "vite": "^4.4.0"
            }
        }
    
    def _generate_vite_config(self) -> str:
        """Gera configuração do Vite."""
        return """import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
})"""
    
    def _generate_index_html(self, project_structure: ProjectStructure) -> str:
        """Gera arquivo index.html."""
        return f"""<!DOCTYPE html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{project_structure.project_name}</title>
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.js"></script>
  </body>
</html>"""
    
    async def _generate_components(self, project_path: Path, table_metadata: TableMetadata, 
                                 crud_config: CRUDConfiguration) -> List[str]:
        """Gera componentes Vue."""
        generated_files = []
        
        # Criar diretório de componentes
        components_path = project_path / "src" / "components"
        components_path.mkdir(parents=True, exist_ok=True)
        
        # Componente de formulário
        form_component = await self._generate_form_component(components_path, table_metadata)
        generated_files.append(form_component)
        
        # Componente de tabela
        table_component = await self._generate_table_component(components_path, table_metadata, crud_config)
        generated_files.append(table_component)
        
        # Componente de filtros
        if crud_config.enable_filtering:
            filter_component = await self._generate_filter_component(components_path, table_metadata)
            generated_files.append(filter_component)
        
        return generated_files
    
    async def _generate_form_component(self, components_path: Path, 
                                     table_metadata: TableMetadata) -> str:
        """Gera componente de formulário."""
        form_content = self._generate_form_content(table_metadata)
        
        form_file = components_path / f"{table_metadata.name.title()}Form.vue"
        form_file.write_text(form_content, encoding='utf-8')
        
        return str(form_file)
    
    def _generate_form_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do componente de formulário."""
        class_name = table_metadata.name.title()
        form_fields = []
        
        for field in table_metadata.fields:
            if field.is_primary_key and field.data_type == DataType.INTEGER:
                continue  # Pular ID auto-incremento
            
            field_type = self._map_to_vue_input_type(field.data_type)
            field_required = not field.is_nullable
            
            field_code = f"""    <v-text-field
      v-model="form.{field.name}"
      label="{field.name.title()}"
      type="{field_type}"
      :rules="[v => !!v || '{field.name.title()} é obrigatório']"
      required
    />"""
            form_fields.append(field_code)
        
        fields_str = "\n".join(form_fields)
        
        return f"""<template>
  <v-card>
    <v-card-title>
      {{ isEditing ? 'Editar {class_name}' : 'Novo {class_name}' }}
    </v-card-title>
    
    <v-card-text>
      <v-form ref="form" v-model="valid">
        <v-container>
{fields_str}
        </v-container>
      </v-form>
    </v-card-text>
    
    <v-card-actions>
      <v-spacer></v-spacer>
      <v-btn color="grey" @click="$emit('cancel')">
        Cancelar
      </v-btn>
      <v-btn 
        color="primary" 
        @click="save"
        :disabled="!valid"
      >
        {{ isEditing ? 'Atualizar' : 'Salvar' }}
      </v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import {{ ref, computed }} from 'vue'

const props = defineProps({{
  modelValue: {{
    type: Object,
    default: () => ({{}})
  }},
  isEditing: {{
    type: Boolean,
    default: false
  }}
}})

const emit = defineEmits(['update:modelValue', 'save', 'cancel'])

const form = ref({{ ...props.modelValue }})
const valid = ref(false)

const save = () => {{
  if (valid.value) {{
    emit('update:modelValue', form.value)
    emit('save', form.value)
  }}
}}
</script>"""
    
    def _map_to_vue_input_type(self, data_type: DataType) -> str:
        """Mapeia tipos do sistema para tipos de input Vue."""
        type_mapping = {
            DataType.STRING: "text",
            DataType.INTEGER: "number",
            DataType.DECIMAL: "number",
            DataType.BOOLEAN: "checkbox",
            DataType.DATE: "date",
            DataType.DATETIME: "datetime-local",
            DataType.TEXT: "textarea",
            DataType.UUID: "text",
            DataType.JSON: "textarea"
        }
        
        return type_mapping.get(data_type, "text")
    
    async def _generate_table_component(self, components_path: Path, 
                                      table_metadata: TableMetadata, 
                                      crud_config: CRUDConfiguration) -> str:
        """Gera componente de tabela."""
        table_content = self._generate_table_content(table_metadata, crud_config)
        
        table_file = components_path / f"{table_metadata.name.title()}Table.vue"
        table_file.write_text(table_content, encoding='utf-8')
        
        return str(table_file)
    
    def _generate_table_content(self, table_metadata: TableMetadata, 
                              crud_config: CRUDConfiguration) -> str:
        """Gera conteúdo do componente de tabela."""
        class_name = table_metadata.name.title()
        table_headers = []
        
        for field in table_metadata.fields:
            header_code = f"""    {{ text: '{field.name.title()}', value: '{field.name}', sortable: true }},"""
            table_headers.append(header_code)
        
        # Adicionar coluna de ações
        table_headers.append("""    { text: 'Ações', value: 'actions', sortable: false },""")
        
        headers_str = "\n".join(table_headers)
        
        return f"""<template>
  <v-data-table
    :headers="headers"
    :items="items"
    :loading="loading"
    :search="search"
    class="elevation-1"
  >
    <template v-slot:top>
      <v-toolbar flat>
        <v-toolbar-title>{class_name}s</v-toolbar-title>
        <v-divider class="mx-4" inset vertical></v-divider>
        <v-spacer></v-spacer>
        <v-text-field
          v-model="search"
          append-icon="mdi-magnify"
          label="Pesquisar"
          single-line
          hide-details
        ></v-text-field>
        <v-btn
          color="primary"
          dark
          class="mb-2"
          @click="$emit('create')"
        >
          Novo {class_name}
        </v-btn>
      </v-toolbar>
    </template>
    
    <template v-slot:item.actions="{{ item }}">
      <v-icon
        small
        class="mr-2"
        @click="$emit('edit', item)"
      >
        mdi-pencil
      </v-icon>
      <v-icon
        small
        @click="$emit('delete', item)"
      >
        mdi-delete
      </v-icon>
    </template>
  </v-data-table>
</template>

<script setup>
import {{ ref }} from 'vue'

defineProps({{
  items: {{
    type: Array,
    default: () => []
  }},
  loading: {{
    type: Boolean,
    default: false
  }}
}})

defineEmits(['create', 'edit', 'delete'])

const search = ref('')

const headers = [
{headers_str}
]
</script>"""
    
    async def _generate_filter_component(self, components_path: Path, 
                                       table_metadata: TableMetadata) -> str:
        """Gera componente de filtros."""
        filter_content = self._generate_filter_content(table_metadata)
        
        filter_file = components_path / f"{table_metadata.name.title()}Filter.vue"
        filter_file.write_text(filter_content, encoding='utf-8')
        
        return str(filter_file)
    
    def _generate_filter_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do componente de filtros."""
        class_name = table_metadata.name.title()
        filter_fields = []
        
        for field in table_metadata.fields:
            if field.data_type in [DataType.STRING, DataType.TEXT]:
                field_code = f"""    <v-text-field
      v-model="filters.{field.name}"
      label="Filtrar por {field.name.title()}"
      clearable
    />"""
                filter_fields.append(field_code)
        
        fields_str = "\n".join(filter_fields)
        
        return f"""<template>
  <v-card>
    <v-card-title>Filtros</v-card-title>
    <v-card-text>
      <v-row>
{fields_str}
      </v-row>
    </v-card-text>
    <v-card-actions>
      <v-spacer></v-spacer>
      <v-btn @click="clearFilters">Limpar</v-btn>
      <v-btn color="primary" @click="applyFilters">Aplicar</v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import {{ ref }} from 'vue'

const filters = ref({{}})

const emit = defineEmits(['filter'])

const clearFilters = () => {{
  filters.value = {{}}
  emit('filter', {{}})
}}

const applyFilters = () => {{
  emit('filter', filters.value)
}}
</script>"""
    
    async def _generate_pages(self, project_path: Path, table_metadata: TableMetadata, 
                            crud_config: CRUDConfiguration) -> List[str]:
        """Gera páginas do Vue Router."""
        generated_files = []
        
        # Criar diretório de páginas
        pages_path = project_path / "src" / "pages"
        pages_path.mkdir(parents=True, exist_ok=True)
        
        # Página de listagem
        list_page = await self._generate_list_page(pages_path, table_metadata, crud_config)
        generated_files.append(list_page)
        
        # Página de formulário
        form_page = await self._generate_form_page(pages_path, table_metadata)
        generated_files.append(form_page)
        
        return generated_files
    
    async def _generate_list_page(self, pages_path: Path, table_metadata: TableMetadata, 
                                crud_config: CRUDConfiguration) -> str:
        """Gera página de listagem."""
        list_content = self._generate_list_page_content(table_metadata, crud_config)
        
        list_file = pages_path / f"{table_metadata.name.title()}List.vue"
        list_file.write_text(list_content, encoding='utf-8')
        
        return str(list_file)
    
    def _generate_list_page_content(self, table_metadata: TableMetadata, 
                                  crud_config: CRUDConfiguration) -> str:
        """Gera conteúdo da página de listagem."""
        class_name = table_metadata.name.title()
        
        return f"""<template>
  <v-container>
    <v-row>
      <v-col cols="12">
        <h1 class="text-h4 mb-4">{class_name}s</h1>
      </v-col>
    </v-row>
    
    <v-row v-if="showFilters">
      <v-col cols="12">
        <{class_name}Filter @filter="handleFilter" />
      </v-col>
    </v-row>
    
    <v-row>
      <v-col cols="12">
        <{class_name}Table
          :items="items"
          :loading="loading"
          @create="createItem"
          @edit="editItem"
          @delete="deleteItem"
        />
      </v-col>
    </v-row>
    
    <v-dialog v-model="showForm" max-width="600px">
      <{class_name}Form
        v-model="currentItem"
        :is-editing="isEditing"
        @save="saveItem"
        @cancel="cancelForm"
      />
    </v-dialog>
  </v-container>
</template>

<script setup>
import {{ ref, onMounted }} from 'vue'
import {{ useRouter }} from 'vue-router'
import {{ use{class_name}Store }} from '@/stores/{table_metadata.name.lower()}_store'
import {class_name}Table from '@/components/{class_name}Table.vue'
import {class_name}Filter from '@/components/{class_name}Filter.vue'
import {class_name}Form from '@/components/{class_name}Form.vue'

const router = useRouter()
const store = use{class_name}Store()

const items = ref([])
const loading = ref(false)
const showForm = ref(false)
const showFilters = ref({str(crud_config.enable_filtering).lower()})
const currentItem = ref({{}})
const isEditing = ref(false)

onMounted(async () => {{
  await loadItems()
}})

const loadItems = async () => {{
  loading.value = true
  try {{
    items.value = await store.getAll()
  }} catch (error) {{
    console.error('Erro ao carregar itens:', error)
  }} finally {{
    loading.value = false
  }}
}}

const createItem = () => {{
  currentItem.value = {{}}
  isEditing.value = false
  showForm.value = true
}}

const editItem = (item) => {{
  currentItem.value = {{ ...item }}
  isEditing.value = true
  showForm.value = true
}}

const saveItem = async (item) => {{
  try {{
    if (isEditing.value) {{
      await store.update(item)
    }} else {{
      await store.create(item)
    }}
    await loadItems()
    showForm.value = false
  }} catch (error) {{
    console.error('Erro ao salvar item:', error)
  }}
}}

const deleteItem = async (item) => {{
  if (confirm('Tem certeza que deseja excluir este item?')) {{
    try {{
      await store.delete(item.id)
      await loadItems()
    }} catch (error) {{
      console.error('Erro ao excluir item:', error)
    }}
  }}
}}

const cancelForm = () => {{
  showForm.value = false
  currentItem.value = {{}}
}}

const handleFilter = (filters) => {{
  // Implementar lógica de filtro
  console.log('Filtros aplicados:', filters)
}}
</script>"""
    
    async def _generate_form_page(self, pages_path: Path, table_metadata: TableMetadata) -> str:
        """Gera página de formulário."""
        form_content = self._generate_form_page_content(table_metadata)
        
        form_file = pages_path / f"{table_metadata.name.title()}Form.vue"
        form_file.write_text(form_content, encoding='utf-8')
        
        return str(form_file)
    
    def _generate_form_page_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo da página de formulário."""
        class_name = table_metadata.name.title()
        
        return f"""<template>
  <v-container>
    <v-row>
      <v-col cols="12">
        <h1 class="text-h4 mb-4">
          {{ isEditing ? 'Editar {class_name}' : 'Novo {class_name}' }}
        </h1>
      </v-col>
    </v-row>
    
    <v-row>
      <v-col cols="12" md="8">
        <{class_name}Form
          v-model="form"
          :is-editing="isEditing"
          @save="saveItem"
          @cancel="goBack"
        />
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import {{ ref, onMounted, computed }} from 'vue'
import {{ useRoute, useRouter }} from 'vue-router'
import {{ use{class_name}Store }} from '@/stores/{table_metadata.name.lower()}_store'
import {class_name}Form from '@/components/{class_name}Form.vue'

const route = useRoute()
const router = useRouter()
const store = use{class_name}Store()

const form = ref({{}})
const loading = ref(false)

const isEditing = computed(() => !!route.params.id)

onMounted(async () => {{
  if (isEditing.value) {{
    await loadItem()
  }}
}})

const loadItem = async () => {{
  loading.value = true
  try {{
    form.value = await store.getById(route.params.id)
  }} catch (error) {{
    console.error('Erro ao carregar item:', error)
    router.push('/{table_metadata.name.lower()}s')
  }} finally {{
    loading.value = false
  }}
}}

const saveItem = async (item) => {{
  try {{
    if (isEditing.value) {{
      await store.update(item)
    }} else {{
      await store.create(item)
    }}
    router.push('/{table_metadata.name.lower()}s')
  }} catch (error) {{
    console.error('Erro ao salvar item:', error)
  }}
}}

const goBack = () => {{
  router.push('/{table_metadata.name.lower()}s')
}}
</script>"""
    
    async def _generate_stores(self, project_path: Path, table_metadata: TableMetadata) -> List[str]:
        """Gera stores do Pinia."""
        generated_files = []
        
        # Criar diretório de stores
        stores_path = project_path / "src" / "stores"
        stores_path.mkdir(parents=True, exist_ok=True)
        
        # Store principal
        store_content = self._generate_store_content(table_metadata)
        
        store_file = stores_path / f"{table_metadata.name.lower()}_store.js"
        store_file.write_text(store_content, encoding='utf-8')
        generated_files.append(str(store_file))
        
        return generated_files
    
    def _generate_store_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do store Pinia."""
        class_name = table_metadata.name.title()
        
        return f"""import {{ defineStore }} from 'pinia'
import {{ {class_name}Service }} from '@/services/{class_name}Service'

export const use{class_name}Store = defineStore('{table_metadata.name.lower()}', {{
  state: () => ({{
    items: [],
    loading: false,
    error: null
  }}),
  
  getters: {{
    getItemById: (state) => (id) => {{
      return state.items.find(item => item.id === id)
    }}
  }},
  
  actions: {{
    async getAll() {{
      this.loading = true
      this.error = null
      try {{
        const service = new {class_name}Service()
        this.items = await service.getAll()
        return this.items
      }} catch (error) {{
        this.error = error.message
        throw error
      }} finally {{
        this.loading = false
      }}
    }},
    
    async getById(id) {{
      this.loading = true
      this.error = null
      try {{
        const service = new {class_name}Service()
        return await service.getById(id)
      }} catch (error) {{
        this.error = error.message
        throw error
      }} finally {{
        this.loading = false
      }}
    }},
    
    async create(item) {{
      this.loading = true
      this.error = null
      try {{
        const service = new {class_name}Service()
        const newItem = await service.create(item)
        this.items.push(newItem)
        return newItem
      }} catch (error) {{
        this.error = error.message
        throw error
      }} finally {{
        this.loading = false
      }}
    }},
    
    async update(item) {{
      this.loading = true
      this.error = null
      try {{
        const service = new {class_name}Service()
        const updatedItem = await service.update(item)
        const index = this.items.findIndex(i => i.id === item.id)
        if (index !== -1) {{
          this.items[index] = updatedItem
        }}
        return updatedItem
      }} catch (error) {{
        this.error = error.message
        throw error
      }} finally {{
        this.loading = false
      }}
    }},
    
    async delete(id) {{
      this.loading = true
      this.error = null
      try {{
        const service = new {class_name}Service()
        await service.delete(id)
        this.items = this.items.filter(item => item.id !== id)
      }} catch (error) {{
        this.error = error.message
        throw error
      }} finally {{
        this.loading = false
      }}
    }}
  }}
}})"""
    
    async def _generate_services(self, project_path: Path, table_metadata: TableMetadata) -> List[str]:
        """Gera serviços para comunicação com API."""
        generated_files = []
        
        # Criar diretório de serviços
        services_path = project_path / "src" / "services"
        services_path.mkdir(parents=True, exist_ok=True)
        
        # Serviço principal
        service_content = self._generate_service_content(table_metadata)
        
        service_file = services_path / f"{table_metadata.name.title()}Service.js"
        service_file.write_text(service_content, encoding='utf-8')
        generated_files.append(str(service_file))
        
        return generated_files
    
    def _generate_service_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do serviço."""
        class_name = table_metadata.name.title()
        api_endpoint = table_metadata.name.lower()
        
        return f"""import axios from 'axios'

const API_BASE_URL = 'http://localhost:5000/api/v1'

export class {class_name}Service {{
  constructor() {{
    this.api = axios.create({{
      baseURL: API_BASE_URL,
      headers: {{
        'Content-Type': 'application/json'
      }}
    }})
  }}
  
  async getAll() {{
    try {{
      const response = await this.api.get(`/{api_endpoint}`)
      return response.data
    }} catch (error) {{
      console.error('Erro ao buscar {api_endpoint}s:', error)
      throw error
    }}
  }}
  
  async getById(id) {{
    try {{
      const response = await this.api.get(`/{api_endpoint}/${{id}}`)
      return response.data
    }} catch (error) {{
      console.error(`Erro ao buscar {api_endpoint} ${{id}}:`, error)
      throw error
    }}
  }}
  
  async create(data) {{
    try {{
      const response = await this.api.post(`/{api_endpoint}`, data)
      return response.data
    }} catch (error) {{
      console.error('Erro ao criar {api_endpoint}:', error)
      throw error
    }}
  }}
  
  async update(data) {{
    try {{
      const response = await this.api.put(`/{api_endpoint}/${{data.id}}`, data)
      return response.data
    }} catch (error) {{
      console.error(`Erro ao atualizar {api_endpoint} ${{data.id}}:`, error)
      throw error
    }}
  }}
  
  async delete(id) {{
    try {{
      await this.api.delete(`/{api_endpoint}/${{id}}`)
    }} catch (error) {{
      console.error(`Erro ao excluir {api_endpoint} ${{id}}:`, error)
      throw error
    }}
  }}
}}"""
    
    async def _generate_router(self, project_path: Path, table_metadata: TableMetadata) -> str:
        """Gera configuração do Vue Router."""
        router_content = self._generate_router_content(table_metadata)
        
        router_file = project_path / "src" / "router" / "index.js"
        router_file.parent.mkdir(parents=True, exist_ok=True)
        router_file.write_text(router_content, encoding='utf-8')
        
        return str(router_file)
    
    def _generate_router_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do router."""
        class_name = table_metadata.name.title()
        route_name = table_metadata.name.lower()
        
        return f"""import {{ createRouter, createWebHistory }} from 'vue-router'
import {class_name}List from '@/pages/{class_name}List.vue'
import {class_name}Form from '@/pages/{class_name}Form.vue'

const routes = [
  {{
    path: '/',
    redirect: '/{route_name}s'
  }},
  {{
    path: '/{route_name}s',
    name: '{class_name}List',
    component: {class_name}List
  }},
  {{
    path: '/{route_name}s/new',
    name: '{class_name}New',
    component: {class_name}Form
  }},
  {{
    path: '/{route_name}s/:id/edit',
    name: '{class_name}Edit',
    component: {class_name}Form,
    props: true
  }}
]

const router = createRouter({{
  history: createWebHistory(),
  routes
}})

export default router"""
    
    async def _generate_app(self, project_path: Path, table_metadata: TableMetadata) -> str:
        """Gera arquivo App.vue."""
        app_content = self._generate_app_content(table_metadata)
        
        app_file = project_path / "src" / "App.vue"
        app_file.write_text(app_content, encoding='utf-8')
        
        return str(app_file)
    
    def _generate_app_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do App.vue."""
        class_name = table_metadata.name.title()
        
        return f"""<template>
  <v-app>
    <v-app-bar app color="primary" dark>
      <v-toolbar-title>{class_name} Management</v-toolbar-title>
    </v-app-bar>
    
    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>

<script setup>
// App principal
</script>"""
    
    async def _generate_main(self, project_path: Path, project_structure: ProjectStructure) -> str:
        """Gera arquivo main.js."""
        main_content = self._generate_main_content(project_structure)
        
        main_file = project_path / "src" / "main.js"
        main_file.write_text(main_content, encoding='utf-8')
        
        return str(main_file)
    
    def _generate_main_content(self, project_structure: ProjectStructure) -> str:
        """Gera conteúdo do main.js."""
        return """import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import vuetify from './plugins/vuetify'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(vuetify)

app.mount('#app')"""
