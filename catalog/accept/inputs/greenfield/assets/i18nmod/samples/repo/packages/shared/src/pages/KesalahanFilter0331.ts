// shared/pages/KesalahanFilter0331.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFilter0331(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.list.notice'));
  lines.push(t("shared.banner.note", { amount: fmtRp(total) }));
  lines.push("pakai t('shared.form.hint') untuk teks");
  lines.push(t ('shared.form.action'));
  lines.push(tp("shared.count.stores", items.length));
  return lines;
}

