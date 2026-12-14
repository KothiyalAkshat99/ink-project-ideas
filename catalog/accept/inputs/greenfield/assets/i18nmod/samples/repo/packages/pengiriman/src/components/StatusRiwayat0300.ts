// pengiriman/components/StatusRiwayat0300.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRiwayat0300(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.caption'));
  lines.push("pakai t('pengiriman.list.title') untuk teks");
  lines.push(t ('pengiriman.form.label'));
  lines.push(t("pengiriman.summary.note"));
  return lines;
}

