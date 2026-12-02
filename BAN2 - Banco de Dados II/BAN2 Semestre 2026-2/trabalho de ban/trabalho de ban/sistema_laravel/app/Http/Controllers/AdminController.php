<?php

namespace App\Http\Controllers;

use App\Domain\Catalogo;
use App\Domain\Repositorio;
use App\Domain\Servico;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\View\View;
use Throwable;

class AdminController extends Controller
{
    private Repositorio $repo;
    private Servico $servico;

    public function __construct()
    {
        $this->repo = new Repositorio(DB::connection()->getPdo());
        $this->servico = new Servico($this->repo);
    }

    public function dashboard(): View
    {
        return view('dashboard', ['dados' => $this->repo->dashboard()]);
    }

    public function clientes(Request $request): View
    {
        $busca = $this->busca($request);
        return view('clientes.index', [
            'lista' => $this->repo->clientes($busca, $this->pagina($request)),
            'busca' => $busca,
        ]);
    }

    public function clienteNovo(): View
    {
        return view('clientes.form', ['cliente'=>[], 'id'=>null]);
    }

    public function clienteDetalhe(int $id): View
    {
        return view('clientes.show', ['cliente'=>$this->repo->cliente($id) ?? abort(404)]);
    }

    public function clienteEditar(int $id): View
    {
        return view('clientes.form', ['cliente'=>$this->repo->cliente($id) ?? abort(404), 'id'=>$id]);
    }

    public function clienteSalvar(Request $request): RedirectResponse
    {
        return $this->executarEscrita(function () use ($request) {
            $id = $this->servico->salvarCliente($request->all(), null);
            return redirect()->route('clientes.show', $id);
        });
    }

    public function clienteAtualizar(Request $request, int $id): RedirectResponse
    {
        return $this->executarEscrita(function () use ($request, $id) {
            $this->servico->salvarCliente($request->all(), $id);
            return redirect()->route('clientes.show', $id);
        });
    }

    public function locacoes(Request $request): View
    {
        $filtros = [
            'busca'=>$this->busca($request),
            'de'=>is_string($request->query('de')) ? $request->query('de') : '',
            'ate'=>is_string($request->query('ate')) ? $request->query('ate') : '',
        ];
        return view('locacoes.index', [
            'lista'=>$this->repo->locacoes($filtros, $this->pagina($request)),
            'filtros'=>$filtros,
        ]);
    }

    public function locacaoNova(): View
    {
        return view('locacoes.form', [
            'campos'=>Catalogo::LOCACAO,
            'opcoes'=>$this->opcoes(Catalogo::LOCACAO),
        ]);
    }

    public function locacaoSalvar(Request $request): RedirectResponse
    {
        return $this->executarEscrita(function () use ($request) {
            $id = $this->servico->criarLocacao($request->all());
            return redirect()->route('locacoes.show', $id);
        });
    }

    public function locacaoDetalhe(int $id): View
    {
        $locacao = $this->repo->locacao($id) ?? abort(404);
        return view('locacoes.show', [
            'locacao'=>$locacao,
            'adicionais'=>$this->repo->adicionaisLocacao($id),
            'multas'=>$this->repo->multasLocacao($id),
            'opcoesAdicionais'=>$this->repo->opcoes('adicionais'),
        ]);
    }

    public function devolver(Request $request, int $id): RedirectResponse
    {
        return $this->executarEscrita(function () use ($request, $id) {
            $this->servico->devolver($id, $request->all());
            return redirect()->route('locacoes.show', $id);
        });
    }

    public function adicionarAdicional(Request $request, int $id): RedirectResponse
    {
        return $this->executarEscrita(function () use ($request, $id) {
            $this->servico->adicionarAdicional($id, $request->all());
            return redirect()->route('locacoes.show', $id);
        });
    }

    public function removerAdicional(int $id, int $adicional): RedirectResponse
    {
        return $this->executarEscrita(function () use ($id, $adicional) {
            $this->servico->removerAdicional($id, $adicional);
            return redirect()->route('locacoes.show', $id);
        });
    }

    public function adicionarMulta(Request $request, int $id): RedirectResponse
    {
        return $this->executarEscrita(function () use ($request, $id) {
            $this->servico->adicionarMulta($id, $request->all());
            return redirect()->route('locacoes.show', $id);
        });
    }

    public function removerMulta(int $id, int $multa): RedirectResponse
    {
        return $this->executarEscrita(function () use ($id, $multa) {
            $this->servico->removerMulta($id, $multa);
            return redirect()->route('locacoes.show', $id);
        });
    }

    public function multas(Request $request): View
    {
        return view('multas.index', ['lista'=>$this->repo->multas($this->pagina($request))]);
    }

    public function cadastros(Request $request, string $area): View
    {
        [$tabela, $chave, $titulo, $campos] = $this->meta($area);
        $busca = $this->busca($request);
        return view('cadastros.index', [
            'area'=>$area, 'chave'=>$chave, 'titulo'=>$titulo, 'campos'=>$campos,
            'lista'=>$this->repo->todos($area, $busca, $this->pagina($request)),
            'busca'=>$busca,
        ]);
    }

    public function cadastroNovo(string $area): View
    {
        [,,$titulo,$campos] = $this->meta($area);
        return view('cadastros.form', [
            'area'=>$area, 'titulo'=>$titulo, 'campos'=>$campos,
            'opcoes'=>$this->opcoes($campos), 'registro'=>[], 'id'=>null,
        ]);
    }

    public function cadastroDetalhe(string $area, int $id): View
    {
        [,$chave,$titulo,$campos] = $this->meta($area);
        $registro = ($area === 'veiculos' ? $this->repo->veiculoDetalhe($id) : $this->repo->encontrar($area,$id)) ?? abort(404);
        return view('cadastros.show', [
            'area'=>$area,'chave'=>$chave,'titulo'=>$titulo,'campos'=>$campos,
            'registro'=>$registro,'veiculosFrota'=>$area==='frotas'?$this->repo->veiculosFrota($id):[],
        ]);
    }

    public function cadastroEditar(string $area, int $id): View
    {
        [,,$titulo,$campos] = $this->meta($area);
        return view('cadastros.form', [
            'area'=>$area,'titulo'=>$titulo,'campos'=>$campos,
            'opcoes'=>$this->opcoes($campos),
            'registro'=>$this->repo->encontrar($area,$id) ?? abort(404),'id'=>$id,
        ]);
    }

    public function cadastroSalvar(Request $request, string $area): RedirectResponse
    {
        $this->meta($area);
        return $this->executarEscrita(function () use ($request, $area) {
            $id = $this->servico->salvarCadastro($area, $request->all(), null);
            return redirect()->route('cadastros.show', [$area,$id]);
        });
    }

    public function cadastroAtualizar(Request $request, string $area, int $id): RedirectResponse
    {
        $this->meta($area);
        return $this->executarEscrita(function () use ($request, $area, $id) {
            $this->servico->salvarCadastro($area, $request->all(), $id);
            return redirect()->route('cadastros.show', [$area,$id]);
        });
    }

    private function executarEscrita(callable $acao): RedirectResponse
    {
        try {
            return $acao()->with('sucesso', 'Alterações salvas com sucesso.');
        } catch (Throwable $e) {
            return back()->withInput()->withErrors(['form'=>Servico::mensagemErro($e)]);
        }
    }

    private function meta(string $area): array
    {
        return Catalogo::ENTIDADES[$area] ?? abort(404);
    }

    private function opcoes(array $campos): array
    {
        $opcoes = [];
        foreach ($campos as [, $tipo]) {
            if (in_array($tipo, ['clientes','agencias','frotas','veiculos','status','adicionais'], true) && !isset($opcoes[$tipo])) {
                $opcoes[$tipo] = $this->repo->opcoes($tipo);
            }
        }
        return $opcoes;
    }

    private function busca(Request $request): string
    {
        $valor = $request->query('busca', '');
        return is_string($valor) ? trim($valor) : '';
    }

    private function pagina(Request $request): int
    {
        return max(1, (int)$request->query('pagina', 1));
    }
}
