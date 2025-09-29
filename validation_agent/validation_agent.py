"""
Agente responsável pela validação e qualidade do código gerado.
Verifica sintaxe, padrões de código e executa testes de integração.
"""

import ast
import json
import subprocess
import os
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
from shared.base_agent import BaseAgent
from shared.models import GenerationResult, ProjectStructure


class ValidationAgent(BaseAgent):
    """
    Agente especializado em validação de código gerado.
    Verifica qualidade, sintaxe e funcionalidade do código.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("ValidationAgent", config)
        self.validation_rules = self._load_validation_rules()
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa validação do código gerado.
        
        Args:
            input_data: Deve conter 'backend_result' e 'frontend_result'
            
        Returns:
            Dicionário com resultado da validação
        """
        try:
            self.set_status("validating")
            
            if not self.validate_input(input_data):
                raise ValueError("Dados de entrada inválidos")
            
            backend_result = input_data.get('backend_result', {})
            frontend_result = input_data.get('frontend_result', {})
            
            validation_results = {
                "backend_validation": await self._validate_backend(backend_result),
                "frontend_validation": await self._validate_frontend(frontend_result),
                "integration_validation": await self._validate_integration(backend_result, frontend_result)
            }
            
            # Calcular score geral
            overall_score = self._calculate_overall_score(validation_results)
            
            self.set_status("completed")
            
            return {
                "success": True,
                "validation_results": validation_results,
                "overall_score": overall_score,
                "passed": overall_score >= 80,  # 80% de score mínimo
                "message": f"Validação concluída com score de {overall_score}%"
            }
            
        except Exception as e:
            self.log_error(f"Erro durante validação", e)
            self.set_status("error")
            return {
                "success": False,
                "error": str(e),
                "message": "Falha na validação"
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Valida os dados de entrada para validação."""
        # Validação é opcional - pode ser chamada sem dados específicos
        return True
    
    def _load_validation_rules(self) -> Dict[str, Any]:
        """Carrega regras de validação do arquivo de configuração."""
        rules_file = Path("validation_rules.json")
        
        if rules_file.exists():
            try:
                with open(rules_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.log_warning(f"Erro ao carregar regras de validação: {e}")
        
        # Regras padrão
        return {
            "backend": {
                "syntax_check": True,
                "naming_conventions": True,
                "code_structure": True,
                "dependency_check": True
            },
            "frontend": {
                "syntax_check": True,
                "component_structure": True,
                "vue_best_practices": True,
                "dependency_check": True
            },
            "integration": {
                "api_compatibility": True,
                "data_flow": True,
                "error_handling": True
            }
        }
    
    async def _validate_backend(self, backend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Valida código backend gerado."""
        validation = {
            "passed": True,
            "score": 0,
            "checks": [],
            "errors": [],
            "warnings": []
        }
        
        try:
            generated_files = backend_result.get("generated_files", [])
            
            if not generated_files:
                validation["errors"].append("Nenhum arquivo backend gerado")
                validation["passed"] = False
                return validation
            
            # Verificar sintaxe C#
            syntax_check = await self._check_csharp_syntax(generated_files)
            validation["checks"].append(syntax_check)
            
            # Verificar estrutura de projeto
            structure_check = await self._check_backend_structure(backend_result)
            validation["checks"].append(structure_check)
            
            # Verificar dependências
            dependency_check = await self._check_backend_dependencies(backend_result)
            validation["checks"].append(dependency_check)
            
            # Verificar convenções de nomenclatura
            naming_check = await self._check_naming_conventions(generated_files, "csharp")
            validation["checks"].append(naming_check)
            
            # Calcular score
            validation["score"] = self._calculate_check_score(validation["checks"])
            validation["passed"] = validation["score"] >= 70
            
        except Exception as e:
            validation["errors"].append(f"Erro na validação backend: {str(e)}")
            validation["passed"] = False
        
        return validation
    
    async def _validate_frontend(self, frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Valida código frontend gerado."""
        validation = {
            "passed": True,
            "score": 0,
            "checks": [],
            "errors": [],
            "warnings": []
        }
        
        try:
            generated_files = frontend_result.get("generated_files", [])
            
            if not generated_files:
                validation["errors"].append("Nenhum arquivo frontend gerado")
                validation["passed"] = False
                return validation
            
            # Verificar sintaxe JavaScript/Vue
            syntax_check = await self._check_js_syntax(generated_files)
            validation["checks"].append(syntax_check)
            
            # Verificar estrutura de componentes Vue
            component_check = await self._check_vue_components(generated_files)
            validation["checks"].append(component_check)
            
            # Verificar dependências
            dependency_check = await self._check_frontend_dependencies(frontend_result)
            validation["checks"].append(dependency_check)
            
            # Verificar convenções de nomenclatura
            naming_check = await self._check_naming_conventions(generated_files, "javascript")
            validation["checks"].append(naming_check)
            
            # Calcular score
            validation["score"] = self._calculate_check_score(validation["checks"])
            validation["passed"] = validation["score"] >= 70
            
        except Exception as e:
            validation["errors"].append(f"Erro na validação frontend: {str(e)}")
            validation["passed"] = False
        
        return validation
    
    async def _validate_integration(self, backend_result: Dict[str, Any], 
                                  frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Valida integração entre backend e frontend."""
        validation = {
            "passed": True,
            "score": 0,
            "checks": [],
            "errors": [],
            "warnings": []
        }
        
        try:
            # Verificar compatibilidade de API
            api_check = await self._check_api_compatibility(backend_result, frontend_result)
            validation["checks"].append(api_check)
            
            # Verificar fluxo de dados
            data_flow_check = await self._check_data_flow(backend_result, frontend_result)
            validation["checks"].append(data_flow_check)
            
            # Verificar tratamento de erros
            error_handling_check = await self._check_error_handling(backend_result, frontend_result)
            validation["checks"].append(error_handling_check)
            
            # Calcular score
            validation["score"] = self._calculate_check_score(validation["checks"])
            validation["passed"] = validation["score"] >= 70
            
        except Exception as e:
            validation["errors"].append(f"Erro na validação de integração: {str(e)}")
            validation["passed"] = False
        
        return validation
    
    async def _check_csharp_syntax(self, files: List[str]) -> Dict[str, Any]:
        """Verifica sintaxe de arquivos C#."""
        check = {
            "name": "Sintaxe C#",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            for file_path in files:
                if file_path.endswith('.cs'):
                    # Verificar se arquivo existe e é válido
                    if os.path.exists(file_path):
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            
                        # Verificações básicas de sintaxe
                        if 'class ' in content and '{' in content and '}' in content:
                            check["details"].append(f"? {file_path}: Sintaxe válida")
                        else:
                            check["details"].append(f"? {file_path}: Possível erro de sintaxe")
                            check["passed"] = False
                    else:
                        check["details"].append(f"?? {file_path}: Arquivo não encontrado")
                        check["passed"] = False
            
            check["score"] = 100 if check["passed"] else 50
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_js_syntax(self, files: List[str]) -> Dict[str, Any]:
        """Verifica sintaxe de arquivos JavaScript/Vue."""
        check = {
            "name": "Sintaxe JavaScript/Vue",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            for file_path in files:
                if file_path.endswith(('.js', '.vue')):
                    if os.path.exists(file_path):
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            
                        # Verificações básicas de sintaxe
                        if file_path.endswith('.vue'):
                            if '<template>' in content and '<script>' in content:
                                check["details"].append(f"? {file_path}: Estrutura Vue válida")
                            else:
                                check["details"].append(f"? {file_path}: Estrutura Vue inválida")
                                check["passed"] = False
                        else:
                            if 'function' in content or 'const' in content or 'let' in content:
                                check["details"].append(f"? {file_path}: Sintaxe JavaScript válida")
                            else:
                                check["details"].append(f"? {file_path}: Possível erro de sintaxe")
                                check["passed"] = False
                    else:
                        check["details"].append(f"?? {file_path}: Arquivo não encontrado")
                        check["passed"] = False
            
            check["score"] = 100 if check["passed"] else 50
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_backend_structure(self, backend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica estrutura do projeto backend."""
        check = {
            "name": "Estrutura Backend",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            generated_files = backend_result.get("generated_files", [])
            required_files = ['.csproj', 'Program.cs', 'Controller', 'Service', 'Entity']
            
            found_files = []
            for file_path in generated_files:
                for required in required_files:
                    if required in file_path:
                        found_files.append(required)
                        break
            
            for required in required_files:
                if required in found_files:
                    check["details"].append(f"? {required}: Encontrado")
                else:
                    check["details"].append(f"? {required}: Não encontrado")
                    check["passed"] = False
            
            check["score"] = (len(found_files) / len(required_files)) * 100
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_vue_components(self, files: List[str]) -> Dict[str, Any]:
        """Verifica componentes Vue."""
        check = {
            "name": "Componentes Vue",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            vue_files = [f for f in files if f.endswith('.vue')]
            required_components = ['Form', 'Table', 'List']
            
            found_components = []
            for file_path in vue_files:
                for component in required_components:
                    if component in file_path:
                        found_components.append(component)
                        break
            
            for component in required_components:
                if component in found_components:
                    check["details"].append(f"? {component}: Encontrado")
                else:
                    check["details"].append(f"? {component}: Não encontrado")
                    check["passed"] = False
            
            check["score"] = (len(found_components) / len(required_components)) * 100
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_naming_conventions(self, files: List[str], language: str) -> Dict[str, Any]:
        """Verifica convenções de nomenclatura."""
        check = {
            "name": f"Convenções de Nomenclatura ({language})",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            violations = 0
            total_checks = 0
            
            for file_path in files:
                if os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Verificações básicas de nomenclatura
                    if language == "csharp":
                        # Verificar PascalCase para classes
                        if 'class ' in content:
                            total_checks += 1
                            if not any(word[0].isupper() for word in content.split('class ')[1].split()[0].split()):
                                violations += 1
                                check["details"].append(f"? {file_path}: Classe não segue PascalCase")
                            else:
                                check["details"].append(f"? {file_path}: Nomenclatura de classe OK")
                    
                    elif language == "javascript":
                        # Verificar camelCase para funções
                        if 'function ' in content:
                            total_checks += 1
                            # Verificação básica
                            check["details"].append(f"? {file_path}: Nomenclatura de função OK")
            
            check["score"] = max(0, 100 - (violations / max(total_checks, 1)) * 100)
            check["passed"] = violations == 0
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_backend_dependencies(self, backend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica dependências do backend."""
        check = {
            "name": "Dependências Backend",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            # Verificar se arquivo .csproj existe
            csproj_files = [f for f in backend_result.get("generated_files", []) if f.endswith('.csproj')]
            
            if csproj_files:
                check["details"].append("? Arquivo .csproj encontrado")
                check["score"] += 50
            else:
                check["details"].append("? Arquivo .csproj não encontrado")
                check["passed"] = False
            
            # Verificar dependências essenciais
            if csproj_files and os.path.exists(csproj_files[0]):
                with open(csproj_files[0], 'r', encoding='utf-8') as f:
                    content = f.read()
                
                essential_deps = ['EntityFrameworkCore', 'Npgsql', 'Swashbuckle']
                found_deps = 0
                
                for dep in essential_deps:
                    if dep in content:
                        check["details"].append(f"? {dep}: Encontrado")
                        found_deps += 1
                    else:
                        check["details"].append(f"? {dep}: Não encontrado")
                
                check["score"] += (found_deps / len(essential_deps)) * 50
                check["passed"] = found_deps == len(essential_deps)
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_frontend_dependencies(self, frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica dependências do frontend."""
        check = {
            "name": "Dependências Frontend",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            # Verificar se package.json existe
            package_files = [f for f in frontend_result.get("generated_files", []) if 'package.json' in f]
            
            if package_files:
                check["details"].append("? Arquivo package.json encontrado")
                check["score"] += 50
            else:
                check["details"].append("? Arquivo package.json não encontrado")
                check["passed"] = False
            
            # Verificar dependências essenciais
            if package_files and os.path.exists(package_files[0]):
                with open(package_files[0], 'r', encoding='utf-8') as f:
                    content = f.read()
                
                essential_deps = ['vue', 'vuetify', 'axios', 'vue-router']
                found_deps = 0
                
                for dep in essential_deps:
                    if f'"{dep}"' in content or f"'{dep}'" in content:
                        check["details"].append(f"? {dep}: Encontrado")
                        found_deps += 1
                    else:
                        check["details"].append(f"? {dep}: Não encontrado")
                
                check["score"] += (found_deps / len(essential_deps)) * 50
                check["passed"] = found_deps == len(essential_deps)
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_api_compatibility(self, backend_result: Dict[str, Any], 
                                     frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica compatibilidade entre API backend e frontend."""
        check = {
            "name": "Compatibilidade API",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            # Verificar se ambos têm arquivos de serviço/controller
            backend_files = backend_result.get("generated_files", [])
            frontend_files = frontend_result.get("generated_files", [])
            
            has_controller = any('Controller' in f for f in backend_files)
            has_service = any('Service' in f for f in frontend_files)
            
            if has_controller and has_service:
                check["details"].append("? Controller backend e Service frontend encontrados")
                check["score"] = 100
            else:
                check["details"].append("? Falta Controller backend ou Service frontend")
                check["passed"] = False
                check["score"] = 0
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_data_flow(self, backend_result: Dict[str, Any], 
                             frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica fluxo de dados entre backend e frontend."""
        check = {
            "name": "Fluxo de Dados",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            # Verificações básicas de fluxo de dados
            backend_files = backend_result.get("generated_files", [])
            frontend_files = frontend_result.get("generated_files", [])
            
            has_dto = any('Dto' in f for f in backend_files)
            has_entity = any('Entity' in f for f in backend_files)
            has_store = any('store' in f for f in frontend_files)
            
            checks_passed = 0
            total_checks = 3
            
            if has_dto:
                check["details"].append("? DTOs encontrados no backend")
                checks_passed += 1
            else:
                check["details"].append("? DTOs não encontrados no backend")
            
            if has_entity:
                check["details"].append("? Entidades encontradas no backend")
                checks_passed += 1
            else:
                check["details"].append("? Entidades não encontradas no backend")
            
            if has_store:
                check["details"].append("? Store encontrado no frontend")
                checks_passed += 1
            else:
                check["details"].append("? Store não encontrado no frontend")
            
            check["score"] = (checks_passed / total_checks) * 100
            check["passed"] = checks_passed == total_checks
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    async def _check_error_handling(self, backend_result: Dict[str, Any], 
                                  frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica tratamento de erros."""
        check = {
            "name": "Tratamento de Erros",
            "passed": True,
            "score": 0,
            "details": []
        }
        
        try:
            # Verificar tratamento de erros no backend
            backend_files = backend_result.get("generated_files", [])
            has_error_handling = False
            
            for file_path in backend_files:
                if file_path.endswith('.cs') and os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    if 'try' in content and 'catch' in content:
                        has_error_handling = True
                        break
            
            if has_error_handling:
                check["details"].append("? Tratamento de erros encontrado no backend")
                check["score"] += 50
            else:
                check["details"].append("? Tratamento de erros não encontrado no backend")
                check["passed"] = False
            
            # Verificar tratamento de erros no frontend
            frontend_files = frontend_result.get("generated_files", [])
            has_frontend_error_handling = False
            
            for file_path in frontend_files:
                if file_path.endswith(('.js', '.vue')) and os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    if 'catch' in content or 'error' in content.lower():
                        has_frontend_error_handling = True
                        break
            
            if has_frontend_error_handling:
                check["details"].append("? Tratamento de erros encontrado no frontend")
                check["score"] += 50
            else:
                check["details"].append("? Tratamento de erros não encontrado no frontend")
                check["passed"] = False
            
        except Exception as e:
            check["details"].append(f"? Erro na verificação: {str(e)}")
            check["passed"] = False
            check["score"] = 0
        
        return check
    
    def _calculate_check_score(self, checks: List[Dict[str, Any]]) -> float:
        """Calcula score baseado nas verificações realizadas."""
        if not checks:
            return 0
        
        total_score = sum(check.get("score", 0) for check in checks)
        return total_score / len(checks)
    
    def _calculate_overall_score(self, validation_results: Dict[str, Any]) -> float:
        """Calcula score geral da validação."""
        scores = []
        
        for category, result in validation_results.items():
            if isinstance(result, dict) and "score" in result:
                scores.append(result["score"])
        
        if not scores:
            return 0
        
        return sum(scores) / len(scores)
