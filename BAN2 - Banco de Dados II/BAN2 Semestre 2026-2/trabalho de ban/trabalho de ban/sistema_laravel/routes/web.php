<?php

use App\Http\Controllers\AdminController;
use Illuminate\Support\Facades\Route;

Route::get('/', [AdminController::class, 'dashboard'])->name('dashboard');

Route::get('/clientes', [AdminController::class, 'clientes'])->name('clientes.index');
Route::get('/clientes/novo', [AdminController::class, 'clienteNovo'])->name('clientes.create');
Route::post('/clientes', [AdminController::class, 'clienteSalvar'])->name('clientes.store');
Route::get('/clientes/{id}', [AdminController::class, 'clienteDetalhe'])->whereNumber('id')->name('clientes.show');
Route::get('/clientes/{id}/editar', [AdminController::class, 'clienteEditar'])->whereNumber('id')->name('clientes.edit');
Route::put('/clientes/{id}', [AdminController::class, 'clienteAtualizar'])->whereNumber('id')->name('clientes.update');

Route::get('/locacoes', [AdminController::class, 'locacoes'])->name('locacoes.index');
Route::get('/locacoes/nova', [AdminController::class, 'locacaoNova'])->name('locacoes.create');
Route::post('/locacoes', [AdminController::class, 'locacaoSalvar'])->name('locacoes.store');
Route::get('/locacoes/{id}', [AdminController::class, 'locacaoDetalhe'])->whereNumber('id')->name('locacoes.show');
Route::post('/locacoes/{id}/devolucao', [AdminController::class, 'devolver'])->whereNumber('id')->name('locacoes.devolver');
Route::post('/locacoes/{id}/adicionais', [AdminController::class, 'adicionarAdicional'])->whereNumber('id')->name('locacoes.adicionais.store');
Route::delete('/locacoes/{id}/adicionais/{adicional}', [AdminController::class, 'removerAdicional'])->whereNumber('id')->whereNumber('adicional')->name('locacoes.adicionais.destroy');
Route::post('/locacoes/{id}/multas', [AdminController::class, 'adicionarMulta'])->whereNumber('id')->name('locacoes.multas.store');
Route::delete('/locacoes/{id}/multas/{multa}', [AdminController::class, 'removerMulta'])->whereNumber('id')->whereNumber('multa')->name('locacoes.multas.destroy');

Route::get('/multas', [AdminController::class, 'multas'])->name('multas.index');

Route::get('/cadastros/{area}', [AdminController::class, 'cadastros'])->name('cadastros.index');
Route::get('/cadastros/{area}/novo', [AdminController::class, 'cadastroNovo'])->name('cadastros.create');
Route::post('/cadastros/{area}', [AdminController::class, 'cadastroSalvar'])->name('cadastros.store');
Route::get('/cadastros/{area}/{id}', [AdminController::class, 'cadastroDetalhe'])->whereNumber('id')->name('cadastros.show');
Route::get('/cadastros/{area}/{id}/editar', [AdminController::class, 'cadastroEditar'])->whereNumber('id')->name('cadastros.edit');
Route::put('/cadastros/{area}/{id}', [AdminController::class, 'cadastroAtualizar'])->whereNumber('id')->name('cadastros.update');
