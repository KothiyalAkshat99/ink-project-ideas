// toko/components/MenuKesalahan0072.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKesalahan0072(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.dialog.action') untuk teks");
  lines.push(t('toko.empty.action'));
  lines.push(t('toko.banner.action'));
  lines.push(t('toko.error.title'));
  lines.push(t('toko.list.note', { amount: fmtRp(total) }));
  lines.push(t('toko.error.hint'));
  return lines;
}

