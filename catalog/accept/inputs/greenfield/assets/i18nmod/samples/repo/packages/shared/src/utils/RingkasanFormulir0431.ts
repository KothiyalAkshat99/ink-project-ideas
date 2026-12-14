// shared/utils/RingkasanFormulir0431.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanFormulir0431(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.header.subtitle'));
  lines.push("pakai t('shared.form.help') untuk teks");
  lines.push(t("shared.dialog.help"));
  lines.push(t ('shared.summary.notice'));
  lines.push(t('shared.list.help'));
  return lines;
}

