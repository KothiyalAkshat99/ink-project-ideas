// checkout/components/MenuKesalahan0456.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKesalahan0456(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.detail.title') untuk teks");
  lines.push(t('checkout.form.help'));
  lines.push(t('checkout.banner.subtitle'));
  return lines;
}

