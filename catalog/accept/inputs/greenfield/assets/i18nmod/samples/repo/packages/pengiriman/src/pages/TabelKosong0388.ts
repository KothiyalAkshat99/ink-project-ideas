// pengiriman/pages/TabelKosong0388.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKosong0388(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.hint'));
  lines.push(t("pengiriman.empty.subtitle", { amount: fmtRp(total) }));
  // TODO: t('pengiriman.empty.title') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.detail.title'));
  lines.push(t('pengiriman.detail.subtitle'));
  lines.push("pakai t('pengiriman.dialog.subtitle') untuk teks");
  lines.push(t('pengiriman.dialog.subtitle'));
  return lines;
}

