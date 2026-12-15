// shared/components/BantuanDetail0450.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDetail0450(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.footer.cta') untuk teks");
  lines.push(t('shared.dialog.title'));
  lines.push(tp("shared.count.stores", items.length));
  return lines;
}

