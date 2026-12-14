// shared/pages/FormulirKesalahan0229.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKesalahan0229(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.empty.subtitle') untuk teks");
  lines.push(t('shared.empty.help'));
  lines.push(t('shared.empty.cta'));
  return lines;
}

