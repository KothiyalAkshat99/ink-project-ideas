// pencarian/pages/BantuanMenu0181.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanMenu0181(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.form.title"));
  lines.push("pakai t('pencarian.banner.label') untuk teks");
  lines.push(t('pencarian.banner.hint'));
  lines.push(tp('pencarian.count.photos', items.length));
  return lines;
}

