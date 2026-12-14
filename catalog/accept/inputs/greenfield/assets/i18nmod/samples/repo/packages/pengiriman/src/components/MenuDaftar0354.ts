// pengiriman/components/MenuDaftar0354.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDaftar0354(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.banner.label') untuk teks");
  lines.push(t('pengiriman.detail.action'));
  lines.push(t("pengiriman.form.action", { amount: fmtRp(total) }));
  return lines;
}

