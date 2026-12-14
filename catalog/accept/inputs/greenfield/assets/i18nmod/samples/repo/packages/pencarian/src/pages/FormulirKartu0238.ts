// pencarian/pages/FormulirKartu0238.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKartu0238(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.summary.subtitle'));
  lines.push(t('pencarian.summary.help'));
  lines.push(t('pencarian.header.note'));
  lines.push("pakai t('pencarian.header.title') untuk teks");
  lines.push(t('pencarian.form.action'));
  lines.push(t('pencarian.header.title'));
  lines.push(t('pencarian.banner.cta'));
  return lines;
}

